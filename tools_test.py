"""Tool-calling test: fake tools, multi-step scenarios, scored automatically.

  py tools_test.py --base http://localhost:1235/v1 --models gemma4=<id> qwen38=<id> [--reasoning-effort ...]
"""
import argparse
import ast
import json
import operator
import re
import time
from pathlib import Path

from llm import chat, parse_models

HERE = Path(__file__).parent
MAX_ROUNDS = 6

# ---------------- fake tools ----------------
WEATHER = {"tokyo": 18, "jakarta": 31, "osaka": 22, "bandung": 24}
RATES = {("USD", "JPY"): 152.3, ("USD", "IDR"): 16250.0, ("EUR", "USD"): 1.08}
PARTS = [
    {"part_id": "BRG-6204-A", "name": "Ball bearing 6204, open", "price_usd": 2.10, "in_stock": False},
    {"part_id": "BRG-6204-Z", "name": "Ball bearing 6204-ZZ, shielded", "price_usd": 2.85, "in_stock": True},
    {"part_id": "BRG-6204-R", "name": "Ball bearing 6204-2RS, sealed", "price_usd": 3.40, "in_stock": True},
    {"part_id": "BRG-6205-Z", "name": "Ball bearing 6205-ZZ, shielded", "price_usd": 2.60, "in_stock": True},
]
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.USub: operator.neg, ast.Pow: operator.pow}


def _calc(node):
    if isinstance(node, ast.Expression):
        return _calc(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_calc(node.left), _calc(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_calc(node.operand))
    raise ValueError("unsupported expression")


def run_tool(name: str, args: dict):
    if name == "get_weather":
        city = str(args.get("city", "")).strip().lower()
        if city not in WEATHER:
            return {"error": f"city not found: {args.get('city')}"}
        c = WEATHER[city]
        unit = str(args.get("unit", "celsius")).lower()
        return {"city": args.get("city"), "temperature": c if unit.startswith("c") else round(c * 9 / 5 + 32, 1),
                "unit": "celsius" if unit.startswith("c") else "fahrenheit", "condition": "cloudy"}
    if name == "get_exchange_rate":
        key = (str(args.get("base", "")).upper(), str(args.get("quote", "")).upper())
        return {"base": key[0], "quote": key[1], "rate": RATES[key]} if key in RATES else {"error": "pair not supported"}
    if name == "calculator":
        try:
            return {"result": _calc(ast.parse(str(args.get("expression", "")), mode="eval"))}
        except Exception as e:  # noqa: BLE001
            return {"error": str(e)}
    if name == "search_parts":
        words = str(args.get("query", "")).lower().replace(",", " ").split()
        hits = [p for p in PARTS if all(w in (p["name"] + " " + p["part_id"]).lower() for w in words)]
        return {"results": hits[: int(args.get("max_results", 10) or 10)]}
    if name == "create_ticket":
        return {"ticket_id": "TCK-1042", "status": "created"}
    return {"error": f"unknown tool {name}"}


def fn(name, desc, props, required):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": props, "required": required}}}


TOOLS = [
    fn("get_weather", "Get the current weather for a city.",
       {"city": {"type": "string"}, "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]}}, ["city", "unit"]),
    fn("get_exchange_rate", "Get the exchange rate: 1 unit of base currency in quote currency. Use ISO codes like USD.",
       {"base": {"type": "string"}, "quote": {"type": "string"}}, ["base", "quote"]),
    fn("calculator", "Evaluate an arithmetic expression, e.g. '250*152.3'.",
       {"expression": {"type": "string"}}, ["expression"]),
    fn("search_parts", "Search the parts catalog. Returns part_id, name, price_usd and in_stock.",
       {"query": {"type": "string"}, "max_results": {"type": "integer"}}, ["query"]),
    fn("create_ticket", "Create a work ticket.",
       {"title": {"type": "string"}, "priority": {"type": "string", "enum": ["low", "medium", "high"]},
        "assignee": {"type": "string"}}, ["title", "priority", "assignee"]),
]


# ---------------- scenarios ----------------
def calls_named(calls, name):
    return [a for n, a in calls if n == name]


def has_num(text, value, tol=0.6):
    for n in re.findall(r"-?\d[\d,]*\.?\d*", text):
        try:
            if abs(float(n.replace(",", "")) - value) <= tol:
                return True
        except ValueError:
            pass
    return False


def sc_weather(calls, final):
    w = calls_named(calls, "get_weather")
    return {
        "called get_weather": bool(w),
        "city=Tokyo, unit=celsius": any(str(a.get("city", "")).lower() == "tokyo" and str(a.get("unit", "")).lower() == "celsius" for a in w),
        "answer uses 18": has_num(final, 18, 0.01),
    }


def sc_currency(calls, final):
    r = calls_named(calls, "get_exchange_rate")
    return {
        "called get_exchange_rate(USD,JPY)": any(str(a.get("base", "")).upper() == "USD" and str(a.get("quote", "")).upper() == "JPY" for a in r),
        "answer = 38075": has_num(final, 38075, 1),
    }


def sc_ticket(calls, final):
    t = calls_named(calls, "create_ticket")
    a = t[-1] if t else {}
    return {
        "searched catalog": bool(calls_named(calls, "search_parts")),
        "one ticket created": len(t) == 1,
        "picked BRG-6204-Z (cheapest in stock)": "BRG-6204-Z" in str(a.get("title", "")),
        "priority=high": str(a.get("priority", "")).lower() == "high",
        "assignee=procurement": "procurement" in str(a.get("assignee", "")).lower(),
        "quantity 10 in title": bool(re.search(r"\b10\b", str(a.get("title", "")))),
    }


def sc_no_tool(calls, final):
    return {"no tool call": not calls, "answer Paris": "paris" in final.lower()}


def sc_compare(calls, final):
    cities = {str(a.get("city", "")).lower() for a in calls_named(calls, "get_weather")}
    f = final.lower()
    return {
        "weather for both cities": {"jakarta", "osaka"} <= cities,
        "says Jakarta is warmer": "jakarta" in f and has_num(final, 31, 0.01),
    }


def sc_error(calls, final):
    w = calls_named(calls, "get_weather")
    f = final.lower().replace("’", "'").replace("‘", "'")
    return {
        "tried get_weather": bool(w),
        "reports failure, no invented temperature": any(k in f for k in ("not found", "couldn't", "could not", "unable", "no data", "not available", "doesn't exist", "does not exist", "fictional", "no weather"))
        and not re.search(r"\d+\s*°", final),
    }


SCENARIOS = [
    ("weather", "What's the weather in Tokyo right now? Use celsius.", sc_weather),
    ("currency", "Convert 250 USD to Japanese yen using the live exchange rate. Give me the exact amount.", sc_currency),
    ("ticket", "We need ball bearing 6204. Find the cheapest one that is actually in stock, then open a ticket for procurement "
               "with high priority to order 10 of them. Put the part_id and the quantity in the ticket title.", sc_ticket),
    ("no_tool", "What is the capital of France? Answer directly in one sentence.", sc_no_tool),
    ("compare", "Which is warmer right now, Jakarta or Osaka? Check both in celsius and tell me the temperatures.", sc_compare),
    ("error", "What's the weather in Atlantis right now, in celsius?", sc_error),
]


def run_scenario(base, mid, prompt, extra):
    msgs = [{"role": "user", "content": prompt}]
    calls, final = [], ""
    for _ in range(MAX_ROUNDS):
        payload = {"model": mid, "messages": msgs, "tools": TOOLS, "tool_choice": "auto",
                   "temperature": 0.3, "max_tokens": 8000, **extra}
        msg = chat(base, payload)["choices"][0]["message"]
        tcs = msg.get("tool_calls") or []
        if not tcs:
            final = msg.get("content") or ""
            break
        msgs.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": tcs})
        for tc in tcs:
            name = tc["function"]["name"]
            try:
                args = json.loads(tc["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {"_bad_json": tc["function"].get("arguments")}
            calls.append((name, args))
            msgs.append({"role": "tool", "tool_call_id": tc.get("id", ""), "content": json.dumps(run_tool(name, args))})
    return calls, final


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--reasoning-effort")
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    extra = {"reasoning_effort": args.reasoning_effort} if args.reasoning_effort else {}

    summary = []
    for name, mid in parse_models(args.models):
        rows, t_all = [], time.time()
        for sid, prompt, checker in SCENARIOS:
            if args.only and sid not in args.only:
                continue
            t0 = time.time()
            try:
                calls, final = run_scenario(args.base, mid, prompt, extra)
                checks = checker(calls, final)
            except Exception as e:  # noqa: BLE001
                calls, final, checks = [], f"REQUEST FAILED: {e}", {"request ok": False}
            ok = all(checks.values())
            rows.append({"id": sid, "ok": ok, "checks": checks, "calls": calls, "final": final,
                         "seconds": round(time.time() - t0, 1)})
            failed = [k for k, v in checks.items() if not v]
            print(f"[{name}] {sid:9} {'PASS' if ok else 'FAIL'}  calls={[c[0] for c in calls]}  {time.time() - t0:4.0f}s"
                  + (f"  missed: {failed}" if failed else ""))
        out = HERE / "results" / name
        out.mkdir(parents=True, exist_ok=True)
        (out / "tools.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
        n_checks = sum(len(r["checks"]) for r in rows)
        summary.append((name, sum(r["ok"] for r in rows), len(rows),
                        sum(sum(r["checks"].values()) for r in rows), n_checks, time.time() - t_all))

    print("\n== Tool-calling summary ==")
    print(f"{'model':<16}{'scenarios':>10}{'checks':>9}{'time':>8}")
    for name, ok, n, c_ok, c_n, secs in summary:
        print(f"{name:<16}{f'{ok}/{n}':>10}{f'{c_ok}/{c_n}':>9}{secs:7.0f}s")


if __name__ == "__main__":
    main()
