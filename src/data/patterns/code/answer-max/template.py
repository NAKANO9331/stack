def maximum_candies(candies, k):
    """二分答案・最大化：每個小孩最多能分到幾顆糖（LC 2226）。

    每人分得越多越難，所以「分不出 k 人」先 False 後 True：
    找第一個「分不出來」的值，答案就是它減 1。
    """
    lo, hi = 1, max(candies) + 1          # 候選：每人 1..max(candies) 顆；多一格 hi 當哨兵
    while lo < hi:                        # @loop 候選 [lo, hi) 還沒空
        mid = (lo + hi) // 2              # @mid 試試看每人 mid 顆
        people = sum(c // mid for c in candies)
        if people < k:                    # @check 不夠 k 人分：mid 不可行
            hi = mid                      # @right 不可行：第一個不可行的在 mid 或更小
        else:
            lo = mid + 1                  # @left 可行：mid 和更小的都可行，往大的找
    return lo - 1                         # @done 第一個不可行的前一個，就是最大的可行值
