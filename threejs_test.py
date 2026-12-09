"""Hard visual test: models write Three.js animations; headless Edge records them as GIFs.

  py threejs_test.py gen     --base http://localhost:1235/v1 --models gemma4=<id> qwen38=<id> gptoss=<id>
  py threejs_test.py capture [--models gemma4 qwen38 gptoss]      # renders results/<model>/scene_*.html -> GIFs
"""
import argparse
import asyncio
import base64
import io
import json
import re
import shutil
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

from llm import chat, parse_models

HERE = Path(__file__).parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

RULES = """
Technical rules (mandatory):
- Output ONE complete, self-contained HTML file in a single ```html code block, nothing else.
- Load Three.js ONLY through this exact import map, then use <script type="module"> with `import * as THREE from 'three';`
  <script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
- No other external files, images, fonts or textures (generate everything procedurally).
- The canvas fills the whole window and handles resize.
- The animation starts automatically with requestAnimationFrame and needs no user input.
- The page must run without JavaScript errors."""

TASKS = {
    "landscape": """Create an animated 3D landscape scene with Three.js:
- Procedural low-poly terrain with hills and mountains, coloured by height (grass, rock, snow on the peaks).
- A lake with an animated water surface (visible moving waves).
- At least 15 trees (trunk + foliage) placed on land, never in the water.
- A sun that moves across the sky over about 20 seconds; the sky colour and lighting change from day to sunset. Shadows enabled.
- The camera orbits the scene slowly and automatically.""" + RULES,
    "engine": """Create an animated 3D cutaway of an inline 4-cylinder engine with Three.js:
- A crankshaft rotating continuously, with 4 crank throws in the correct inline-4 arrangement (throws 1 and 4 together, 2 and 3 at 180 degrees).
- 4 pistons moving inside translucent cylinders. Each connecting rod must stay attached to its piston pin and its crank pin at all times,
  using correct slider-crank kinematics (not a plain sine wave on the piston).
- A flywheel on one end, and an on-screen label showing the RPM.
- Metallic materials with good lighting; the camera orbits slowly and automatically.""" + RULES,
    "garden": """Create an animated 3D Japanese garden scene with Three.js:
- At least 3 cherry blossom (sakura) trees with procedurally branching trunks and pink blossom canopies.
- Sakura petals falling and drifting in the wind (at least 200 petals, continuously recycled).
- Mount Fuji in the background: a large volcano with a snow-capped peak.
- A koi pond with an animated water surface and a few koi fish swimming in it.
- At least two of: a red torii gate, a stone lantern, a wooden arched bridge, raked gravel, stepping stones.
- Soft lighting with shadows; the camera moves slowly and automatically around the garden.""" + RULES,
}


# ---------------------------------------------------------------- generation
def extract_html(text: str) -> str | None:
    blocks = re.findall(r"```(?:html)?\s*\n(.*?)```", text, re.S)
    blocks = [b for b in blocks if "<html" in b.lower() or "three" in b.lower()]
    if blocks:
        return max(blocks, key=len)
    t = text.strip()
    return t if t.lower().startswith(("<!doctype", "<html")) else None


def cmd_gen(args) -> None:
    for name, mid in parse_models(args.models):
        out = HERE / "results" / name
        out.mkdir(parents=True, exist_ok=True)
        meta_path = out / "threejs_meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        for task, prompt in TASKS.items():
            if args.only and task not in args.only:
                continue
            payload = {"model": mid, "messages": [{"role": "user", "content": prompt}],
                       "temperature": 0.6, "max_tokens": args.max_tokens}
            if args.reasoning_effort:
                payload["reasoning_effort"] = args.reasoning_effort
            print(f"[{name}] {task} ...", end=" ", flush=True)
            t0 = time.time()
            try:
                r = chat(args.base, payload, timeout=1800)
                msg = r["choices"][0]["message"]
                text = msg.get("content") or ""
                usage = r.get("usage", {})
                finish = r["choices"][0].get("finish_reason")
            except Exception as e:  # noqa: BLE001
                text, usage, finish = "", {}, f"request failed: {e}"
            dt = time.time() - t0
            (out / f"scene_{task}.reply.md").write_text(text, encoding="utf-8")
            html = extract_html(text)
            if html:
                (out / f"scene_{task}.html").write_text(html, encoding="utf-8")
            toks = usage.get("completion_tokens", 0)
            meta[task] = {"seconds": round(dt, 1), "tokens": toks,
                          "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                          "finish_reason": finish, "html_saved": bool(html), "html_chars": len(html or "")}
            print(f"{dt:.0f}s, {toks} tok, finish={finish}, html={'yes' if html else 'NO'}")
            meta_path.write_text(json.dumps(meta, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- capture
class CDP:
    def __init__(self, ws):
        self.ws, self.n, self.events = ws, 0, []

    async def call(self, method, **params):
        self.n += 1
        mid = self.n
        await self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(await self.ws.recv())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})
            self.events.append(msg)


def page_errors(events) -> list[str]:
    errs = []
    for e in events:
        m, p = e.get("method"), e.get("params", {})
        if m == "Runtime.exceptionThrown":
            d = p.get("exceptionDetails", {})
            errs.append((d.get("exception", {}).get("description") or d.get("text", "exception")).splitlines()[0])
        elif m == "Runtime.consoleAPICalled" and p.get("type") == "error":
            errs.append(" ".join(str(a.get("value", a.get("description", ""))) for a in p.get("args", []))[:200])
        elif m == "Log.entryAdded" and p.get("entry", {}).get("level") == "error":
            errs.append(p["entry"].get("text", "")[:200])
    return list(dict.fromkeys(errs))


TIME_SCALE = 0.33  # page clock runs at 1/3 speed while recording, so slow screenshots still give smooth GIFs
SLOW_TIME = """(() => { const S = %s;
  const pn = performance.now.bind(performance), p0 = pn(); performance.now = () => p0 + (pn() - p0) * S;
  const dn = Date.now, d0 = dn(); Date.now = () => d0 + (dn() - d0) * S;
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = cb => raf(() => cb(performance.now())); })();""" % TIME_SCALE


async def record(ws_url, html_path: Path, frames=60, warmup=6.0, size=(800, 450)):
    import websockets
    from PIL import Image
    async with websockets.connect(ws_url, max_size=None) as ws:
        cdp = CDP(ws)
        for d in ("Page", "Runtime", "Log"):
            await cdp.call(f"{d}.enable")
        await cdp.call("Emulation.setDeviceMetricsOverride", width=size[0], height=size[1], deviceScaleFactor=1, mobile=False)
        await cdp.call("Page.addScriptToEvaluateOnNewDocument", source=SLOW_TIME)
        await cdp.call("Log.clear")
        cdp.events.clear()  # Log.enable replays entries from the previous page; don't blame them on this one
        await cdp.call("Page.navigate", url=html_path.resolve().as_uri())
        await asyncio.sleep(warmup)
        renderer = (await cdp.call("Runtime.evaluate", returnByValue=True, expression="""(() => {
            const g = document.createElement('canvas').getContext('webgl');
            const i = g && g.getExtension('WEBGL_debug_renderer_info');
            return g ? (i ? g.getParameter(i.UNMASKED_RENDERER_WEBGL) : 'webgl') : 'no webgl'; })()"""))["result"].get("value")
        imgs, t0 = [], time.time()
        step = 0.12 / TIME_SCALE  # real seconds between frames = 0.12 s of animation
        for k in range(frames):
            wait = t0 + k * step - time.time()
            if wait > 0:
                await asyncio.sleep(wait)
            try:
                shot = await asyncio.wait_for(cdp.call("Page.captureScreenshot", format="jpeg", quality=88), 30)
            except asyncio.TimeoutError:
                cdp.events.append({"method": "Log.entryAdded", "params": {"entry": {
                    "level": "error", "text": f"recorder: screenshot timed out after frame {len(imgs)} (page too slow to render)"}}})
                break
            imgs.append(Image.open(io.BytesIO(base64.b64decode(shot["data"]))).convert("RGB"))
        span = (time.time() - t0) * TIME_SCALE  # animation seconds covered
        return imgs, span, page_errors(cdp.events), renderer


def frame_stats(imgs):
    import numpy as np
    a = [np.asarray(i.resize((160, 90)), dtype=np.float32) for i in imgs]
    detail = float(np.mean([x.std() for x in a]))
    motion = float(np.mean([np.abs(a[k + 1] - a[k]).mean() for k in range(len(a) - 1)]))
    return round(detail, 1), round(motion, 2)


def cmd_capture(args) -> None:
    import socket
    with socket.socket() as s:  # pick a free port each run
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="edge-cap-")
    proc = subprocess.Popen([EDGE, "--headless=new", f"--remote-debugging-port={port}", f"--user-data-dir={tmp}",
                             "--no-first-run", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader",
                             "--window-size=800,450", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                pages = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=2))
                ws_url = next(p["webSocketDebuggerUrl"] for p in pages if p["type"] == "page")
                break
            except Exception:  # noqa: BLE001
                time.sleep(0.3)
        else:
            raise SystemExit("Edge did not start")
        dirs = [HERE / "results" / m for m in args.models] if args.models else \
            sorted(d for d in (HERE / "results").iterdir() if d.is_dir())
        for d in dirs:
            for html in sorted(d.glob("scene_*.html")):
                task = html.stem.removeprefix("scene_")
                if args.only and task not in args.only:
                    continue
                imgs, span, errs, renderer = asyncio.run(record(ws_url, html))
                if len(imgs) < 2:
                    (d / f"scene_{task}_capture.json").write_text(json.dumps(
                        {"gif": None, "errors": errs or ["no frames captured"], "renderer": renderer}, indent=1), encoding="utf-8")
                    print(f"[{d.name}] {task}: NO FRAMES {errs[:2]}")
                    continue
                detail, motion = frame_stats(imgs)
                gif = d / f"scene_{task}.gif"
                small = [i.resize((640, 360)) for i in imgs]
                small[0].save(gif, save_all=True, append_images=small[1:], loop=0,
                              duration=max(40, int(span * 1000 / len(imgs))), optimize=True)
                small[len(small) // 2].save(d / f"scene_{task}_mid.png")
                small[0].save(d / f"scene_{task}_first.png")
                info = {"gif": gif.name, "fps": round(len(imgs) / span, 1), "seconds": round(span, 1),
                        "errors": errs, "renderer": renderer, "detail": detail, "motion": motion}
                (d / f"scene_{task}_capture.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
                print(f"[{d.name}] {task}: {len(imgs)} frames in {span:.1f}s, detail={detail}, motion={motion}, "
                      f"errors={len(errs)} {errs[:2]} renderer={renderer}")
    finally:
        proc.terminate()
        time.sleep(1)
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gen")
    g.add_argument("--base", required=True)
    g.add_argument("--models", nargs="+", required=True)
    g.add_argument("--only", nargs="*")
    g.add_argument("--reasoning-effort")
    g.add_argument("--max-tokens", type=int, default=24000)
    c = sub.add_parser("capture")
    c.add_argument("--models", nargs="*")
    c.add_argument("--only", nargs="*")
    args = ap.parse_args()
    {"gen": cmd_gen, "capture": cmd_capture}[args.cmd](args)


if __name__ == "__main__":
    main()
