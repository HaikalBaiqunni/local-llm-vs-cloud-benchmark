"""Tiny OpenAI-compatible client shared by the test scripts (stdlib only)."""
import json
import urllib.request


def chat(base: str, payload: dict, timeout: int = 900) -> dict:
    req = urllib.request.Request(
        base.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer lm-studio"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def parse_models(specs: list[str]) -> list[tuple[str, str]]:
    """'name=model_id' -> (name, model_id)."""
    out = []
    for s in specs:
        name, _, mid = s.partition("=")
        out.append((name, mid or name))
    return out
