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
