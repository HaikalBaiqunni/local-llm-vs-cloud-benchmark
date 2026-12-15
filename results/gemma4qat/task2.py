def merge_intervals(intervals):
    """
    Merges overlapping or touching intervals.
    
    Args:
        intervals: A list of (start, end) tuples.
        
    Returns:
        A sorted list of (start, end) tuples.
    """
    # Handle empty list case
    if not intervals:
        return []

    # Use sorted() to create a new list, avoiding modification of the input
    sorted_intervals = sorted(intervals)

    # Initialize the output list with the first interval converted to a list 
    # so it can be modified during the merging process
    merged = [[sorted_intervals[0][0], sorted_intervals[0][1]]]

    for i in range(1, len(sorted_intervals)):
        current_start, current_end = sorted_intervals[i]
        last_merged_start, last_merged_end = merged[-1]

        # If the current interval starts before or exactly when the last one ends
        if current_start <= last_merged_end:
            # Merge by updating the end point to the maximum of both ends
            merged[-1][1] = max(last_merged_end, current_end)
        else:
            # No overlap or touching; add the interval as a new entry
            merged.append([current_start, current_end])

    # Convert the inner lists back into tuples to meet the output requirement
    return [tuple(interval) for interval in merged]

if __name__ == "__main__":
    # Test cases
    assert merge_intervals([(1, 3), (3, 5)]) == [(1, 5)]
    assert merge_intervals([(1, 3), (2, 4)]) == [(1, 4)]
    assert merge_intervals([(1, 10), (2, 5), (6, 7)]) == [(1, 10), (6, 7)]
    assert merge_intervals([]) == []
    assert merge_intervals([(1, 5), (6, 10)]) == [(1, 5), (6, 10)]
    
    # Test non-mutation
    original = [(1, 3), (2, 4)]
    merge_intervals(original)
    assert original == [(1, 3), (2, 4)], "The original list was modified!"
    
    print("All tests passed!")
