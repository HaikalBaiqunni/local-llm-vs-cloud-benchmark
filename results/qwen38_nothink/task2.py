def merge_intervals(intervals):
    """
    Merge overlapping or touching intervals.
    
    Args:
        intervals: A list of (start, end) tuples.
        
    Returns:
        A sorted list of merged (start, end) tuples.
        Touching intervals like (1, 3) and (3, 5) are merged into (1, 5).
        The input list is not modified. An empty list returns [].
    """
    if not intervals:
        return []
    
    # Create a sorted copy to avoid modifying the original
    sorted_intervals = sorted(intervals, key=lambda x: (x[0], x[1]))
    
    out = [list(sorted_intervals[0])]  # Use lists for mutability
    
    for s, e in sorted_intervals[1:]:
        if s <= out[-1][1]:
            # Overlapping or touching: extend the end if needed
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    
    # Convert back to tuples for consistent output type
    return [(s, e) for s, e in out]
