"""Build report/index.html from results/<model>/threejs_meta.json, scene_*_capture.json and review.json."""
import html
import json
import shutil
from pathlib import Path

from threejs_test import TASKS

HERE = Path(__file__).parent
OUT = HERE / "docs"
MODELS = [  # folder, display name, detail
    ("gptoss", "gpt-oss-20b", "MXFP4, 12.1 GB, no vision"),
    ("gemma4", "Gemma 4 26B-A4B", "UD-Q3_K_XL, 12.9 GB, vision"),
    ("qwen38", "Qwen3.8-27B", "UD-Q3_K_XL, 13.2 GB, vision"),
    ("qwen4", "Qwen4-35B-A3B", "UD-Q3_K_XL, 31.8 GB (2 shards incl. engram), partly in system RAM, ~37–46 tok/s"),
    ("gemma4qat", "Gemma 4 26B-A4B QAT", "Google QAT Q4_0, 14.4 GB, no MTP draft, ~88–91 tok/s"),
    ("claude", "Claude Opus 5.5 (cloud baseline)", "Anthropic cloud model, written in chat with the same prompt, one attempt, no fixes after seeing the render; time and tokens not comparable; self-scored"),
]
TASK_TITLES = {"landscape": "Landscape: terrain, lake, trees, moving sun", "engine": "Inline-4 engine: crankshaft, rods, pistons", "garden": "Japanese garden: sakura, falling petals, Mount Fuji, koi pond"}


def load(p: Path, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def esc(s) -> str:
    return html.escape(str(s))


def main() -> None:
    import sys
    no_live = "--no-live" in sys.argv  # omit the model-written scene files (for publishing)
    review = load(HERE / "review.json", {})
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)

    cards, rows = {t: [] for t in TASKS}, []
    for folder, name, detail in MODELS:
        d = HERE / "results" / folder
        meta = load(d / "threejs_meta.json", {})
        for task in TASKS:
            m, cap = meta.get(task, {}), load(d / f"scene_{task}_capture.json", {})
            rv = review.get(folder, {}).get(task, {})
            fx = rv.get("fixed")  # {"dir", "score", "error", "fix", "notes"}: shown instead of the broken original
            src = d / fx["dir"] if fx else d
            gif = src / f"scene_{task}.gif"
            live = src / f"scene_{task}.html"
            gif_rel = live_rel = None
            if gif.exists():
                gif_rel = f"assets/{folder}_{task}.gif"
                shutil.copy(gif, OUT / gif_rel)
            if live.exists() and not no_live:
                live_rel = f"assets/{folder}_{task}.html"
                shutil.copy(live, OUT / live_rel)
            errs = cap.get("errors", [])
            score = rv.get("score")
            badge = f"{score if score is not None else '–'}<small>/10</small>"
            score_cell = f"{score if score is not None else '–'}/10"
            fix_html = ""
            if fx:
                badge = f"{score}<small>/10 → </small>{fx['score']}<small>/10 fixed</small>"
                score_cell = f"{score}/10 ({fx['score']} fixed)"
                fix_html = (f"<div class='fix'><p><b>As generated:</b> {esc(fx['error'])}</p>"
                            f"<p><b>Fix applied by the reviewer:</b> {esc(fx['fix'])}</p>"
                            f"<p><b>After the fix (shown):</b> {esc(fx['notes'])}</p></div>")
            rows.append(f"<tr><td>{esc(name)}</td><td>{esc(task)}</td>"
                        f"<td class='num'>{m.get('seconds', '–')} s</td><td class='num'>{m.get('tokens', '–')}</td>"
                        f"<td class='num'>{m.get('reasoning_tokens') if m.get('reasoning_tokens') is not None else '–'}</td>"
                        f"<td class='num'>{m.get('html_chars', 0):,}</td>"
                        f"<td>{'<span class=bad>' + str(len(errs)) + '</span>' if errs else '<span class=good>0</span>'}</td>"
                        f"<td class='num score'>{score_cell}</td></tr>")
            media = (f"<img src='{gif_rel}' alt='{esc(name)} {esc(task)} animation' loading='lazy'>" if gif_rel
                     else "<div class='nogif'>No animation: the model produced no runnable HTML</div>")
            err_html = ("<details class='errs'><summary>" + str(len(errs)) + " JavaScript error(s)</summary><ul>"
                        + "".join(f"<li><code>{esc(e)}</code></li>" for e in errs) + "</ul></details>") if errs else ""
            cards[task].append(f"""
      <article class="card">
        <header><h3>{esc(name)}</h3><span class="score-badge">{badge}</span></header>
        <div class="media">{media}</div>
        <p class="stats">{m.get('seconds', '–')} s to write · {m.get('tokens', '–')} tokens · {m.get('html_chars', 0):,} chars of HTML</p>
        <p class="notes">{esc(rv.get('notes', 'Not reviewed yet.'))}</p>
        {fix_html}
        {err_html}
        {f"<a class='live' href='{live_rel}' target='_blank' rel='noopener'>Open the live scene ↗</a>" if live_rel else ''}
      </article>""")

    sections = "".join(f"""
  <section>
    <h2>{esc(TASK_TITLES.get(t, t))}</h2>
    <details class="prompt"><summary>Prompt given to every model</summary><pre>{esc(TASKS[t])}</pre></details>
    <div class="grid">{''.join(cards[t])}</div>
  </section>""" for t in TASKS)

    gallery = []
    for k, g in enumerate(review.get("fixed_gallery", [])):
        src = HERE / "results" / g["model"] / g["dir"]
        gif, live = src / f"scene_{g['task']}.gif", src / f"scene_{g['task']}.html"
        gif_rel = f"assets/fixed{k}_{g['model']}_{g['task']}.gif"
        shutil.copy(gif, OUT / gif_rel)
        live_rel = None
        if not no_live:
            live_rel = f"assets/fixed{k}_{g['model']}_{g['task']}.html"
            shutil.copy(live, OUT / live_rel)
        gallery.append(f"""
      <article class="card">
        <header><h3>{esc(g['name'])}: {esc(g['title'])}</h3><span class="score-badge">{g['score']}<small>/10 fixed</small></span></header>
        <div class="media"><img src='{gif_rel}' alt='{esc(g['title'])} after fix' loading='lazy'></div>
        <div class='fix'><p><b>As generated:</b> {esc(g['error'])}</p>
          <p><b>Fix applied by the reviewer:</b> {esc(g['fix'])}</p>
          <p><b>After the fix (shown):</b> {esc(g['notes'])}</p></div>
        {f"<a class='live' href='{live_rel}' target='_blank' rel='noopener'>Open the fixed scene ↗</a>" if live_rel else ''}
      </article>""")
    if gallery:
        sections += f"""
  <section>
    <h2>Crashed attempts, after minimal fixes</h2>
    <p class="lede">These runs crashed as generated, so they don't count toward the scores above. Each was fixed with the smallest possible change (listed on the card) and re-recorded, to show what the model was actually capable of. The original files are kept unchanged in the repository.</p>
    <div class="grid">{''.join(gallery)}</div>
  </section>"""

    model_list = "".join(f"<li><b>{esc(n)}</b> — {esc(dt)}</li>" for _, n, dt in MODELS)
    verdict = review.get("verdict", "")
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Three.js Model Showdown</title>
<meta name="claude:search" content="A benchmark report comparing five local language models (gpt-oss, Gemma 4, Gemma 4 QAT, Qwen3.8, Qwen4) and a cloud baseline on writing Three.js animations: a procedural landscape, an inline-4 engine cutaway and a Japanese garden with sakura and Mount Fuji. Each model's result is shown as an animated GIF with a score out of 10, review notes, generation time and token counts, plus a summary table and a verdict. Similar to a model leaderboard or a side-by-side LLM coding showdown.">
<style>
:root {{ --bg:#f6f7f9; --panel:#fff; --text:#1c2330; --muted:#5d6878; --line:#dfe3ea; --accent:#2f6fdb; --good:#1f8a4c; --bad:#c23b3b; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#11151c; --panel:#1a2029; --text:#e6eaf0; --muted:#9aa5b5; --line:#2c3440; --accent:#6ea0ff; --good:#4cc283; --bad:#ff7a7a; }} }}
:root[data-theme="dark"] {{ --bg:#11151c; --panel:#1a2029; --text:#e6eaf0; --muted:#9aa5b5; --line:#2c3440; --accent:#6ea0ff; --good:#4cc283; --bad:#ff7a7a; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--text); font:16px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif; }}
main {{ max-width:1240px; margin:0 auto; padding:32px 16px 64px; }}
h1 {{ font-size:1.9rem; margin:0 0 6px; }} h2 {{ font-size:1.35rem; margin:44px 0 10px; }} h3 {{ margin:0; font-size:1.05rem; }}
.lede {{ color:var(--muted); margin:0 0 20px; max-width:70ch; }}
.panel {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:18px 20px; }}
.verdict {{ border-left:4px solid var(--accent); }}
.verdict p {{ margin:.4em 0; }}
.table-wrap {{ overflow-x:auto; }}
table {{ border-collapse:collapse; width:100%; font-size:.93rem; }}
th, td {{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); white-space:nowrap; }}
th {{ color:var(--muted); font-weight:600; }} td.num {{ text-align:right; font-variant-numeric:tabular-nums; }}
.score {{ font-weight:700; }} .good {{ color:var(--good); }} .bad {{ color:var(--bad); font-weight:700; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(330px, 1fr)); gap:16px; }}
.card {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:14px; display:flex; flex-direction:column; gap:8px; }}
.card header {{ display:flex; justify-content:space-between; align-items:center; }}
.score-badge {{ font-size:1.4rem; font-weight:800; color:var(--accent); }} .score-badge small {{ font-size:.8rem; color:var(--muted); }}
.media img {{ width:100%; aspect-ratio:16/9; object-fit:cover; border-radius:8px; display:block; background:#000; }}
.nogif {{ aspect-ratio:16/9; display:grid; place-items:center; text-align:center; padding:16px; border-radius:8px; border:2px dashed var(--line); color:var(--muted); }}
.stats {{ margin:0; color:var(--muted); font-size:.85rem; }} .notes {{ margin:0; }}
.live {{ color:var(--accent); font-weight:600; text-decoration:none; margin-top:auto; }}
details.prompt {{ margin:0 0 14px; }} details summary {{ cursor:pointer; color:var(--accent); }}
pre {{ white-space:pre-wrap; background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:12px; font-size:.85rem; }}
.fix {{ background:color-mix(in srgb, var(--accent) 9%, transparent); border-left:3px solid var(--accent); border-radius:6px; padding:8px 10px; font-size:.9rem; }} .fix p {{ margin:.25em 0; }}
.errs code {{ font-size:.8rem; color:var(--bad); word-break:break-word; }}
ul.models {{ margin:6px 0 0; padding-left:20px; }}
footer {{ margin-top:44px; color:var(--muted); font-size:.88rem; }}
</style></head><body><main>
  <h1>Three.js Model Showdown</h1>
  <p class="lede">Five local models were each asked to write a complete Three.js animation from the same prompt. Each result was rendered in headless Edge and recorded as a GIF, about 7 seconds of animation at real speed. Hardware: RTX 4090 Laptop (16 GB VRAM), every model fully in VRAM, temperature 0.6. Each scene shows the model's best attempt across several runs: first with an 8,192-token thinking cap, then with no cap and a 32K context. Each card notes which run is shown. When a scene failed on a tiny bug, the card shows the error as generated, the exact fix the reviewer applied, and the fixed result, with both scores. Claude Opus 5.5 (a cloud model) is added as a reference baseline: it wrote each scene once from the same prompt, recorded the same way. Its time and token counts are not comparable, and its scores are self-assessed, so treat them with caution.</p>
  <div class="panel verdict"><h2 style="margin-top:0">Verdict</h2>{verdict}</div>
  <h2>Summary</h2>
  <div class="panel table-wrap"><table>
    <thead><tr><th>Model</th><th>Task</th><th>Time to write</th><th>Tokens</th><th>Thinking tokens</th><th>HTML size</th><th>JS errors</th><th>Score</th></tr></thead>
    <tbody>{''.join(rows)}</tbody></table></div>
  {sections}
  <footer><p><b>Models:</b></p><ul class="models">{model_list}</ul>
  <p>Scores are a single reviewer's judgement of the recorded frames against each prompt's checklist: everything required present, visual quality, and correct motion (for the engine, whether the rods stay attached and the crank phasing is right). Each model got one attempt per task, so a rerun can differ. {'' if no_live else '"Open the live scene" runs the model' + "'" + 's own HTML file, which loads three.js from a CDN.'}</p></footer>
</main></body></html>"""
    (OUT / "index.html").write_text(page, encoding="utf-8")
    print("wrote", OUT / "index.html")


if __name__ == "__main__":
    main()
