# task2.py


def merge_intervals(intervals):
    """
    Merge overlapping or touching intervals.

    Args:
        intervals: A list of (start, end) tuples.

    Returns:
        A new sorted list of merged (start, end) tuples.
        Touching intervals such as (1, 3) and (3, 5) are merged into (1, 5).
        The input list is not modified.
    """
    if not intervals:
        return []

    # Sort a copy of the input so the caller's list is not mutated.
    ordered = sorted(intervals)

    # Use internal mutable lists so we can update the current merged end.
    merged = [list(ordered[0])]

    for start, end in ordered[1:]:
        last_start, last_end = merged[-1]

        if start <= last_end:
            # Merge overlapping or touching intervals, keeping the furthest end.
            if end > last_end:
                merged[-1][1] = end
        else:
            merged.append([start, end])

    # Return tuples as required.
    return [(s, e) for s, e in merged]
