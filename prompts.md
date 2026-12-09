# Coding test for local models

Paste each prompt into a NEW chat (fresh context, reasoning on or off, same for all models).
Save the model's code as: `results/<model>/task1.py`, `task2.py`, `task3.py`
(model folder names: `qwen38`, `gemma4`, `gptoss`, or anything you like).
Then run `py score.py` in this folder.

Also note tok/s from the server log for each run.

---

## Task 1 - TTL + LRU cache (save as task1.py)

```
Write a Python module `task1.py` containing a class `TTLCache`.

Spec:
- `TTLCache(capacity: int, ttl: float, clock=time.monotonic)`; `clock` is a zero-argument callable returning the current time (injectable so tests can fake time).
- `put(key, value)`: stores the value. Updating an existing key replaces the value and resets BOTH its TTL and its recency.
- `get(key, default=None)`: returns the value, or `default` if the key is missing or expired. A hit makes the key most recently used. A get does NOT reset the TTL.
- An entry is expired when `clock() - stored_at >= ttl`.
- `__len__` returns only the number of non-expired entries.
- When the cache is full and a new key is put, first drop all expired entries; only if still full, evict the least recently used entry.
- Include type hints and docstrings. Standard library only. Output only the code.
```

---

## Task 2 - Fix the bugs (save as task2.py)

```
This function should merge overlapping or touching intervals. Input: a list of (start, end) tuples. Output: a sorted list of (start, end) tuples. Touching intervals like (1, 3) and (3, 5) must merge into (1, 5). It must not modify the input list, and an empty list must return []. Find ALL the bugs and give me the corrected, complete module `task2.py` with the function `merge_intervals`. Briefly list the bugs you found.

def merge_intervals(intervals):
    intervals.sort()
    out = [intervals[0]]
    for s, e in intervals[1:]:
        if s < out[-1][1]:
            out[-1][1] = e
        else:
            out.append([s, e])
    return out
```

---

## Task 3 - Expression evaluator (save as task3.py)

```
Write a Python module `task3.py` with a function `evaluate(expr: str) -> float` that evaluates arithmetic expressions without using eval, exec, ast.literal_eval or any similar shortcut.

Spec:
- Supports numbers (integers and decimals), + - * /, parentheses, unary minus (e.g. "-3", "-(1+2)", "2*-3"), and arbitrary whitespace.
- Standard precedence; operators of equal precedence are left-associative.
- Raises ValueError for any syntax problem (empty string, trailing operator, unbalanced parentheses, two numbers in a row, unknown characters, "**").
- Raises ZeroDivisionError on division by zero.
- Include type hints. Standard library only. Output only the code.
```
