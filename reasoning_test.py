"""Reasoning test: problems with checkable answers, scored automatically.

  py reasoning_test.py --base http://localhost:1235/v1 --models gemma4=<id> qwen38=<id> [--reasoning-effort off|low|medium|high]
"""
import argparse
import json
import re
import time
from fractions import Fraction
from pathlib import Path

from llm import chat, parse_models

HERE = Path(__file__).parent
SUFFIX = "\n\nThink it through carefully. End your reply with a final line in exactly this form:\nANSWER: <answer>"

# (id, prompt, kind, expected)  kind: word | num | frac
PROBLEMS = [
    ("riddle_id", "Ibu Budi punya tiga anak. Anak pertama bernama Januari, anak kedua bernama Februari. Siapa nama anak ketiga?", "word", ["budi"]),
    ("bat_ball", "A notebook and a pen cost $1.30 in total. The notebook costs $1.00 more than the pen. How much does the pen cost, in cents?", "num", [15, 0.15]),
    ("weekday", "Today is Tuesday. What day of the week will it be 100 days from today?", "word", ["thursday"]),
    ("letters", "How many times does the letter 'r' appear in the phrase 'strawberry raspberry'?", "num", 6),
    ("boxes", "Three boxes are labeled 'Apples', 'Oranges' and 'Mixed'. Every label is wrong. You take one fruit from the box labeled 'Mixed' and it is an apple. What does the box labeled 'Oranges' actually contain? Answer with one word: Apples, Oranges or Mixed.", "word", ["mixed"]),
    ("sum_3_5", "What is the sum of all integers from 1 to 200 (inclusive) that are divisible by 3 or by 5?", "num", 9368),
    ("thermal", "A steel rod is 2.000 m long at 20 °C and is heated to 120 °C. Its coefficient of linear thermal expansion is 12e-6 per °C. By how many millimetres does it get longer?", "num", 2.4),
    ("dice", "Two fair six-sided dice are rolled. What is the probability that the product of the two numbers is even? Give a reduced fraction.", "frac", Fraction(3, 4)),
    ("ages", "Alice is older than Bob. Carol is younger than Bob. Dave is older than Alice. Who is the second youngest?", "word", ["bob"]),
    ("sheep", "A farmer has 17 sheep. All but 9 run away. How many sheep does the farmer have left?", "num", 9),
    ("clock", "What is the smaller angle, in degrees, between the hour hand and the minute hand of a clock at 3:40?", "num", 130),
    ("gear", "Gear A (20 teeth) drives gear B (60 teeth). Gear B is on the same shaft as gear C (15 teeth), which drives gear D (45 teeth). If gear A turns at 900 rpm, how fast does gear D turn, in rpm?", "num", 100),
]


def final_answer(text: str) -> str | None:
    m = re.findall(r"ANSWER:\s*(.+)", text, re.I)
    if not m:
        return None
    return re.sub(r"[*_`$]", "", m[-1]).strip()


def check(kind: str, expected, ans: str | None) -> bool:
    if not ans:
        return False
    a = ans.lower()
    if kind == "word":
        return any(re.search(rf"\b{e}\b", a) for e in expected)
    if kind == "frac":
        m = re.search(r"(\d+)\s*/\s*(\d+)", a)
        if m:
            return Fraction(int(m[1]), int(m[2])) == expected
        m = re.search(r"\d*\.\d+", a)
        return bool(m) and abs(float(m[0]) - float(expected)) < 1e-3
    targets = expected if isinstance(expected, list) else [expected]
    for n in re.findall(r"-?\d[\d,]*\.?\d*|\.\d+", a):
        try:
            v = float(n.replace(",", ""))
        except ValueError:
            continue
        if any(abs(v - t) < 1e-6 * max(1, abs(t)) for t in targets):
            return True
    return False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--reasoning-effort")
    ap.add_argument("--temperature", type=float, default=0.6)
    ap.add_argument("--only", nargs="*", help="problem ids to run")
    args = ap.parse_args()
    probs = [p for p in PROBLEMS if not args.only or p[0] in args.only]

    summary = []
    for name, mid in parse_models(args.models):
        rows, t_all = [], time.time()
        for pid, prompt, kind, exp in probs:
            payload = {"model": mid, "temperature": args.temperature, "max_tokens": 12000,
                       "messages": [{"role": "user", "content": prompt + SUFFIX}]}
            if args.reasoning_effort:
                payload["reasoning_effort"] = args.reasoning_effort
            t0 = time.time()
            try:
                r = chat(args.base, payload)
                text = r["choices"][0]["message"].get("content") or ""
                toks = r.get("usage", {}).get("completion_tokens", 0)
            except Exception as e:  # noqa: BLE001
                text, toks = f"REQUEST FAILED: {e}", 0
            ans = final_answer(text)
            ok = check(kind, exp, ans)
            rows.append({"id": pid, "ok": ok, "answer": ans, "expected": str(exp),
                         "seconds": round(time.time() - t0, 1), "tokens": toks, "reply": text})
            print(f"[{name}] {pid:10} {'PASS' if ok else 'FAIL'}  answer={ans!r:30} {time.time() - t0:5.0f}s {toks:6} tok")
        out = HERE / "results" / name
        out.mkdir(parents=True, exist_ok=True)
        (out / "reasoning.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
        summary.append((name, sum(r["ok"] for r in rows), len(rows), time.time() - t_all,
                        sum(r["tokens"] for r in rows)))

    print("\n== Reasoning summary ==")
    print(f"{'model':<16}{'score':>8}{'time':>9}{'tokens':>9}")
    for name, ok, n, secs, toks in summary:
        print(f"{name:<16}{f'{ok}/{n}':>8}{secs:8.0f}s{toks:9}")


if __name__ == "__main__":
    main()
