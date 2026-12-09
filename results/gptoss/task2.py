"""
task2.py – Merge overlapping or touching intervals.

The public function `merge_intervals` accepts a list of ``(start, end)`` tuples
and returns a new **sorted** list of merged tuples.  The input list is left
unmodified.  An empty list yields ``[]``.
"""

from __future__ import annotations

from typing import List, Tuple

__all__ = ["merge_intervals"]


def merge_intervals(intervals: List[Tuple[int | float, int | float]]) -> List[Tuple[int | float, int | float]]:
    """
    Merge overlapping or touching intervals.

    Parameters
    ----------
    intervals : list of tuple
        Each element is ``(start, end)``.  The list may be unsorted
        and may contain overlapping or touching intervals.

    Returns
    -------
    list of tuple
        A new list sorted by start coordinate, with any intervals that
        overlap or touch merged into a single interval.

    Notes
    -----
    * The input list is **not** modified.
    * Intervals that touch (e.g. ``(1, 3)`` and ``(3, 5)``) are merged.
    * Empty input returns an empty list.
    """
    # Guard against an empty input – return a new empty list.
    if not intervals:
        return []

    # Work on a copy so that the original list is untouched.
    # Sorting creates a new list; we also convert each tuple to a mutable list
    # so we can update the end value in place.
    sorted_intervals = sorted((list(iv) for iv in intervals), key=lambda iv: iv[0])

    merged: List[List[int | float]] = [sorted_intervals[0]]  # start with the first interval

    for start, end in sorted_intervals[1:]:
        last_start, last_end = merged[-1]

        # If the current interval starts before or exactly at the end of the
        # last interval, they overlap or touch and must be merged.
        if start <= last_end:
            # Keep the maximum end value.
            merged[-1][1] = max(last_end, end)
        else:
            merged.append([start, end])

    # Convert the mutable lists back to tuples before returning.
    return [tuple(iv) for iv in merged]
