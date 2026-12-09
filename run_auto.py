"""Auto-run the coding tasks against a local OpenAI-compatible server, then score.

Examples:
  py run_auto.py --base http://127.0.0.1:1234/v1 --list
  py run_auto.py --base http://127.0.0.1:1234/v1 --models qwen38=qwen3.8-27b gemma4=<id> gptoss=<id>
Add --jit if the server auto-loads models on request; otherwise the script pauses so you can
load each model by hand. Use --reasoning-effort low|medium|high for gpt-oss style models.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
SYMBOLS = {1: "TTLCache", 2: "def merge_intervals", 3: "def evaluate"}


def load_prompts() -> dict[int, str]:
    text = (HERE / "prompts.md").read_text(encoding="utf-8")
    prompts = {}
    for n, part in re.findall(r"## Task (\d+)[^\n]*\n(.*?)(?=\n## Task |\Z)", text, re.S):
        m = re.search(r"```\n(.*?)\n```", part, re.S)
        if m:
            prompts[int(n)] = m.group(1)
    return prompts


def http(base: str, path: str, payload=None, timeout=900):
    req = urllib.request.Request(
        base + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer lm-studio"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def extract_code(reply: str, symbol: str) -> str | None:
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", reply, re.S)
    with_symbol = [b for b in blocks if symbol in b]
    if with_symbol:
        return with_symbol[-1]
    if blocks:
        return max(blocks, key=len)
    # "output only the code" replies are often plain code with no fence
    import ast
    try:
        ast.parse(reply)
        return reply if symbol in reply else None
    except SyntaxError:
        return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--models", nargs="*", default=[], help="name=model_id ...")
    ap.add_argument("--jit", action="store_true", help="server loads models on demand; no pauses")
    ap.add_argument("--temperature", type=float, default=0.6)
    ap.add_argument("--max-tokens", type=int, default=12000)
    ap.add_argument("--reasoning-effort", choices=["none", "low", "medium", "high"])
    args = ap.parse_args()
    base = args.base.rstrip("/")

    if args.list:
        for m in http(base, "/models")["data"]:
            print(m["id"])
        return

    prompts = load_prompts()
    rows = []
    for spec in args.models:
        name, _, model_id = spec.partition("=")
        model_id = model_id or name
        if not args.jit:
            input(f"\nLoad model '{model_id}' ONLY (eject others), then press Enter...")
        out_dir = HERE / "results" / name
        out_dir.mkdir(parents=True, exist_ok=True)
        for n, prompt in sorted(prompts.items()):
            payload = {
                "model": model_id,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": args.temperature,
                "max_tokens": args.max_tokens,
            }
            if args.reasoning_effort:
                payload["reasoning_effort"] = args.reasoning_effort
            print(f"[{name}] task{n} ...", end=" ", flush=True)
            t0 = time.time()
            try:
                resp = http(base, "/chat/completions", payload)
            except Exception as e:  # noqa: BLE001
                print(f"FAILED: {e}")
                rows.append((name, n, "request failed", "-", "-"))
                continue
            dt = time.time() - t0
            reply = resp["choices"][0]["message"].get("content") or ""
            toks = resp.get("usage", {}).get("completion_tokens", 0)
            (out_dir / f"task{n}.reply.md").write_text(reply, encoding="utf-8")
            code = extract_code(reply, SYMBOLS[n])
            if code is None:
                print("no code block found")
                rows.append((name, n, "no code", f"{dt:.0f}s", f"{toks}"))
                continue
            (out_dir / f"task{n}.py").write_text(code, encoding="utf-8")
            print(f"{dt:.0f}s, {toks} tokens, ~{toks / dt:.0f} tok/s overall")
            rows.append((name, n, "saved", f"{dt:.0f}s", f"{toks}"))

    print("\n== Scores ==")
    subprocess.run([sys.executable, str(HERE / "score.py")], check=False)
    print("\n(tok/s above includes prompt processing and thinking time; read the server log for exact generation speed)")


if __name__ == "__main__":
    main()
