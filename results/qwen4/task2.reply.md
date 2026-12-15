## Bugs found

| # | Bug | Why it breaks the spec |
|---|-----|------------------------|
| 1 | `intervals.sort()` sorts **in place** | Mutates the caller's list — explicitly forbidden ("must not modify the input"). Use `sorted(...)`. |
| 2 | `out = [intervals[0]]` with no empty check | `[]` raises `IndexError` instead of returning `[]`. |
| 3 | Merge test uses strict `s < out[-1][1]` | Touching intervals `(1,3)`, `(3,5)` are *not* merged (`3 < 3` is False). Must be `<=`. |
| 4 | `out[-1][1] = e` assigns unconditionally | For a contained interval, e.g. `(1,10), (2,3)`, the end shrinks to `3` → wrong result. Needs `max(out[-1][1], e)`. |
| 5 | Mixed output types: first element is the input **tuple**, later ones are appended as **lists** `[s, e]` | Spec requires a list of tuples; caller gets inconsistent types (and can't rely on immutability). |
| 6 | `out[-1][1] = e` where `out[-1]` *is* the original input tuple | Raises `TypeError: 'tuple' object does not support item assignment`. Even if it were a list, mutating/aliasing caller data is wrong — build fresh tuples. |

(Minor extra robustness note: sorting relies on implicit tuple ordering; I make the key explicit and normalise every element to a new `(start, end)` tuple so no input object is ever shared or mutated.)

## Corrected `task2.py`

```python
"""Merge overlapping or touching intervals.

A single public helper is provided: ``merge_intervals``.
"""

from typing import Iterable, List, Tuple

Interval = Tuple[float, float]


def merge_intervals(intervals: Iterable[Interval]) -> List[Interval]:
    """Return a new sorted list of merged ``(start, end)`` tuples.

    Intervals that overlap *or merely touch* are combined, so ``(1, 3)`` and
    ``(3, 5)`` become ``(1, 5)``.

    Guarantees:
      * the input iterable is never modified (nor are its elements shared);
      * an empty input returns ``[]``;
      * the result is sorted by start, then end, and contains no overlapping
        or touching pairs.

    >>> merge_intervals([])
    []
    >>> merge_intervals([(1, 3), (2, 6), (8, 10), (15, 18)])
    [(1, 6), (8, 10), (15, 18)]
    >>> merge_intervals([(3, 5), (1, 3)])          # touching + unsorted input
    [(1, 5)]
    >>> merge_intervals([(1, 10), (2, 3)])         # nested interval
    [(1, 10)]
    """
    # sorted() copies and re-packs every element into a fresh tuple, so the
    # caller's list and its elements are left untouched.
    items: List[Interval] = sorted((start, end) for start, end in intervals)

    merged: List[Interval] = []
    for start, end in items:
        if merged and start <= merged[-1][1]:          # '<=' merges touching too
            prev_start, prev_end = merged[-1]
            merged[-1] = (prev_start, max(prev_end, end))   # never shrink the end
        else:
            merged.append((start, end))

    return merged


if __name__ == "__main__":
    tests = [
        [],
        [(1, 3)],
        [(1, 3), (3, 5)],                 # touching -> merge
        [(1, 3), (2, 6)],                 # overlap   -> merge
        [(1, 10), (2, 3)],                # nested    -> keep outer
        [(8, 10), (1, 3), (5, 6), (3, 4)],# unsorted  -> sort + merge chain
        [(-5, -1), (-2, 0), (0, 2)],      # negatives + touching
        [(1.5, 2.5), (2.5, 3.5)],         # floats    -> touch merges
    ]
    for case in tests:
        original = list(case)
        print(f"{case!r:40} -> {merge_intervals(case)!r}"
              f"   input unchanged: {original == case}")
```

Run it with `python task2.py` or the doctests with `python -m doctest task2.py -v`.