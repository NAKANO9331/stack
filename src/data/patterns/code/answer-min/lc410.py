def split_array(nums, k):
    def feasible(limit):                # 每段的和都不超過 limit，最多切成幾段？是否 <= k
        pieces, cur = 1, 0
        for x in nums:
            if cur + x > limit:
                pieces += 1
                cur = 0
            cur += x
        return pieces <= k

    lo, hi = max(nums), sum(nums) + 1   # 最大的那段至少要放得下最大元素
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
