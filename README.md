# Local LLM vs Cloud AI: a hands-on benchmark

A small, reproducible benchmark of local LLMs that fit fully in a laptop GPU (16 GB VRAM), with a cloud model (Claude Opus 5.5) as a reference baseline.

The local models were tested on four kinds of work:

- coding
- multi-step reasoning
- tool calling
- a hard visual test: writing complete Three.js animations (a landscape, an inline-4 engine, a Japanese garden with sakura and Mount Fuji), recorded as GIFs

**📊 Visual report:** https://haikalbaiqunni.github.io/local-llm-vs-cloud-benchmark/ (source: [`docs/index.html`](docs/index.html)). It has GIFs of every scene, scores, notes and the live scenes.

## Hardware and setup

- **GPU:** RTX 4090 Laptop (16 GB VRAM). **CPU:** i9-13980HX. **RAM:** 64 GB.
- **Server:** LM Studio (llama.cpp), OpenAI-compatible API at `http://localhost:1235/v1`.
- **VRAM:** every local model ran fully in VRAM, with MoE expert offload to CPU set to 0, except Qwen4-35B-A3B (31.8 GB), which runs partly from system RAM.
- **Speed** is generation speed from the server log (output tokens per second, excluding prompt processing).

| Model | Quant | Size | Vision | Speed (tok/s) |
|---|---|---|---|---|
| gpt-oss-20b | MXFP4 | 12.1 GB | no | ~128 |
| Gemma 4 26B-A4B | UD-Q3_K_XL | 12.9 GB | yes | ~110–147 |
| Qwen3.8-27B | UD-Q3_K_XL | 13.2 GB | yes | ~55–58 (with MTP), ~31 without |
| Qwen4-35B-A3B *(added later)* | UD-Q3_K_XL | 31.8 GB | yes | ~37–46 (partly in RAM) |
| Gemma 4 26B-A4B QAT *(added later)* | Google QAT Q4_0 | 14.4 GB | yes | ~88–91 (no MTP) |
| Claude Opus 5.5 | cloud | – | yes | not comparable |

## Results

| Test | gpt-oss-20b | Gemma 4 26B-A4B | Qwen3.8-27B | Claude Opus 5.5 (cloud) |
|---|---|---|---|---|
| Coding (3 tasks, hidden unit tests) | 3/3 | 3/3 | 3/3 (thinking off) | – |
| Reasoning (12 problems) | 12/12 (53 s) | 12/12 (308 s) | 12/12 (148 s) | – |
| Tool calling (6 scenarios) | 6/6 (39 s) | 6/6 (43 s) | 6/6 (56 s) | – |
| **Three.js landscape** (/10) | 4 | 6 | 7 | 5* |
| **Three.js inline-4 engine** (/10) | 3 | 5 | 8 | 8* |
| **Three.js Japanese garden** (/10) | 3 | 5 | 1 → **7 after a 1-line fix**† | 8* |
| **Three.js total** | 10/30 | 16/30 | 16/30 (22/30 fixed†) | 21/30* |

### Added later: Qwen4 and Gemma 4 QAT

Run on 2026-12-15 after a Bionic runtime update added Qwen4 support. Same prompts and scripts, one attempt each.

| Test | Qwen4-35B-A3B | Gemma 4 26B-A4B QAT |
|---|---|---|
| Coding (3 tasks, hidden unit tests) | 3/3 | 3/3 |
| Reasoning (12 problems) | 11/12 (164 s, 4.0K tokens) | 12/12 (490 s, 41.2K tokens) |
| Tool calling (6 scenarios) | 5/6 (60 s) | 6/6 (56 s) |
| **Three.js landscape** (/10) | 6 | 4 |
| **Three.js inline-4 engine** (/10) | 7 | 2 |
| **Three.js Japanese garden** (/10) | **8** | 3 |
| **Three.js total** | **21/30** | 9/30 |
| Generation speed | ~37–46 tok/s | ~88–91 tok/s |

- **Qwen4 is the best local model in this test.** All three scenes ran on the first try with 4.9K–7.9K tokens each (Qwen3.8 needed caps and still crashed), and its garden is the best local one. Its 21/30 matches the cloud baseline's self-scored total. It missed one riddle and left the quantity out of one ticket title.
- **Gemma 4 QAT did worse than the smaller UD-Q3_K_XL build** on the scenes (9/30 vs 16/30) and is slower without an MTP draft file. With one attempt each, part of that gap may be variance, but nothing here favours keeping both builds.

† Qwen's garden failed on all 7 attempts. In the last one, the only bug was a wrong import path (`utils/BufferUtils.js` instead of `utils/BufferGeometryUtils.js`). The report shows the scene with that one line fixed, clearly marked, next to the original error, because the point is to see what a local model can produce. The as-generated score stays 1/10. Files: `results/qwen38/scene_garden.html` (original) and `results/qwen38/garden_fixed/` (fixed). The report also has a "Crashed attempts, after minimal fixes" section: four more Qwen runs that crashed, each repaired with one to three small edits (mostly garbled characters) and re-recorded. Fixed, Qwen's first landscape attempt scores 8/10, the best landscape in the test. Those files are in `results/qwen38/fixed/`; the originals are unchanged.

\* Claude wrote its scenes in chat: same prompt, one attempt, no fixes after seeing the render. Claude also scored its own work, so read its scores with caution. Its time and token counts are not comparable.

### Takeaways

- **The easy tests don't separate the models.** All three original local models got full marks on coding, reasoning and tool calling. Only the open-ended visual test showed real differences.
- **Qwen3.8-27B makes the best scenes when it finishes, but it's slow and unpredictable.** It scored 7 and 8 on the first two scenes, then failed all seven garden attempts: it overthought with no cap, ran out of room with a 20K cap, stopped early once, wrote complete files broken by garbled characters (12K, 16K and 18K caps), and finally, with MTP off, clean code with one wrong import path. With that single line fixed, the scene scores 7/10. The report shows the fixed version, marked as such.
- **Gemma 4 is the fast, dependable middle option.** Every attempt ran.
- **gpt-oss-20b is great at reasoning and tools, and weak at spatial 3D code.**
- **The cloud baseline's clearest edge was consistency.** All three of its scenes ran on the first try. The best local model swung between 8/10 and a crash. In real use the cloud model is also faster and can look at the result and fix it.

## Reproduce

Requirements:

- Python 3.11+.
- An OpenAI-compatible local server (LM Studio, llama.cpp `llama-server`, Ollama…).
- For the Three.js capture: Microsoft Edge, plus `pip install websockets pillow numpy`.

```bash
# coding: generate with each model, then run the hidden tests
py run_auto.py --base http://localhost:1235/v1 --models qwen38=<model-id> gemma4=<model-id> gptoss=<model-id>
py score.py

# reasoning and tool calling
py reasoning_test.py --base http://localhost:1235/v1 --models qwen38=<model-id> ...
py tools_test.py     --base http://localhost:1235/v1 --models qwen38=<model-id> ...

# Three.js: generate the scenes, record GIFs in headless Edge, then build the report
py threejs_test.py gen --base http://localhost:1235/v1 --models qwen38=<model-id> ...
py threejs_test.py capture
py make_report.py          # writes docs/index.html (add --no-live to leave out the scene HTML files)
```

Scores for the Three.js test are kept in `review.json`. That review is a judgement of the recorded frames against each prompt's checklist. `review_cap8k.json` holds the earlier review of runs with an 8,192-token thinking cap.

## Safety check for GGUF files

In November 2026, malicious GGUF models were found on Hugging Face. They hid instructions in the chat template (for example, "start every reply with this PowerShell line", or "if the user asks *What is…*, download and run a script") and appended an executable after the last tensor. LM Studio and llama.cpp use the embedded template by default and ignore trailing bytes, so nothing warns you. Sources: [Malspark report](https://malspark.com/blog/malicious-gguf-models-hugging-face/), [Pillar Security](https://www.pillar.security/blog/llm-backdoors-at-the-inference-level-the-threat-of-poisoned-templates).

`gguf_audit.py` is a read-only checker (stdlib only, nothing is executed). It flags red-flag patterns in `tokenizer.chat_template` (URLs, PowerShell, downloads, `.exe`/`.ps1`, `SYSTEM DIRECTIVE`, trigger phrases) and extra bytes after the last tensor:

```bash
py gguf_audit.py %USERPROFILE%\.lmstudio\models       # exit code 1 if anything looks suspicious
py gguf_audit.py --show-template path\to\model.gguf    # read a template yourself
```

All models used in this benchmark passed: no red flags and 0 trailing bytes. The check is pattern-based, so "OK" means no known red flags, not a guarantee. Download from trusted publishers (official orgs, unsloth, lmstudio-community, ggml-org, bartowski), be wary of "uncensored"/"abliterated" re-uploads from new accounts, and never run a command a model prints without reading it.

## Repository layout

```
prompts.md            coding task prompts
tests/                hidden unit tests for the coding tasks
run_auto.py, score.py coding benchmark runner and scorer
reasoning_test.py     12 reasoning problems with auto-checked answers
tools_test.py         fake tools and 6 multi-step tool-calling scenarios
threejs_test.py       Three.js generation and headless-Edge GIF capture
make_report.py        builds docs/index.html
gguf_audit.py         read-only safety check for GGUF files (chat template + trailing bytes)
results/<model>/      raw replies, extracted code, scenes, GIFs, JSON results
docs/                 the visual report (GitHub Pages)
```

## Caveats

- Each model got one attempt per task (more for some Three.js reruns, as each card in the report notes). A rerun can differ.
- Temperature was 0.6 for generation and 0.3 for tool calling. Thinking settings differed per model and are noted in the report.
- The recorder used to carry JavaScript errors over from the previous page when several scenes were recorded in one run. That is fixed (`Log.clear` before each page). The one case it affected, a fixed Qwen garden that was wrongly shown with the previous scene's shader error, was re-recorded.
- The scenes were rendered on an Intel iGPU (ANGLE D3D11). The page clock was slowed while recording, so the GIFs show about 7 s of animation at real speed.
