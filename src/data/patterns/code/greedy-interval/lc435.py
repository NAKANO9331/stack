def erase_overlap_intervals(intervals):
    intervals = sorted(intervals, key=lambda x: x[1])
    end, keep = float("-inf"), 0
    for s, e in intervals:
        if s >= end:
            keep += 1
            end = e
    return len(intervals) - keep
