def merge_intervals(intervals):
    """
    Merges overlapping or touching intervals.
    Input: A list of (start, end) tuples.
    Output: A sorted list of (start, end) tuples.
    """
    # Handle empty list case
    if not intervals:
        return []

    # Use sorted() to avoid modifying the original input list
    sorted_intervals = sorted(intervals)
    
    # Initialize output with the first interval as a tuple
    out = [sorted_intervals[0]]

    for s, e in sorted_intervals[1:]:
        last_s, last_e = out[-1]
        
        # Check if current interval touches or overlaps with the last one
        if s <= last_e:
            # Merge by updating the last interval in 'out'
            # We use max() to handle cases where one interval is inside another
            new_end = max(last_e, e)
            out[-1] = (last_s, new_end)
        else:
            # No overlap/touch; append the new interval as a tuple
            out.append((s, e))
            
    return out

if __name__ == "__main__":
    # Test cases
    print(merge_intervals([(1, 3), (3, 5), (6, 8)]))      # Expected: [(1, 5), (6, 8)]
    print(merge_intervals([(1, 10), (2, 5), (6, 7)]))    # Expected: [(1, 10), (6, 7)]
    print(merge_intervals([]))                           # Expected: []
    print(merge_intervals([(1, 2), (2, 3)]))             # Expected: [(1, 3)]
    
    # Verify input is not modified
    original = [(1, 3), (3, 5)]
    merge_intervals(original)
    print(original)                                      # Expected: [(1, 3), (3, 5)]
