def maximum_candies(candies, k):
    lo, hi = 1, max(candies) + 1
    while lo < hi:
        mid = (lo + hi) // 2
        if sum(c // mid for c in candies) < k:   # 不可行：每人 mid 顆分不出 k 人
            hi = mid
        else:
            lo = mid + 1
    return lo - 1                                # 第一個不可行的前一個
