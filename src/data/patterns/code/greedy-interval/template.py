def erase_overlap_intervals(intervals):
    """最少要移除幾個區間，剩下的才互不重疊？（等價於：最多能保留幾個互不重疊的區間）"""
    intervals = sorted(intervals, key=lambda x: x[1])   # @sort 依「結束時間」排序：結束得越早，越不擋後面的區間
    end = float("-inf")                           # 最後一個保留的區間的結束時間
    keep = 0
    for s, e in intervals:                        # @loop 依結束時間，依序看每個區間
        if s >= end:                              # @check 開始時間不早於上一個保留的結束：不重疊
            keep += 1                             # @keep 保留它
            end = e                               # @keep 更新結束時間
    return len(intervals) - keep                  # @done 沒保留的就是要移除的
