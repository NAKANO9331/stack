def lower_bound(nums, target):
    """第一個 >= target 的位置；都比 target 小就回傳 len(nums)。nums 必須已排序。

    判斷 nums[mid] >= target 必須「先 False 後 True」，這就是能二分的原因。
    """
    lo, hi = 0, len(nums)                 # 答案一定落在 [lo, hi]；hi = len(nums) 代表「都不成立」
    while lo < hi:                        # @loop 候選區間 [lo, hi) 還沒空
        mid = (lo + hi) // 2              # @mid 看中間
        if nums[mid] >= target:           # @check 成立：答案在 mid 或更左
            hi = mid                      # @right mid 可能就是答案，保留它
        else:
            lo = mid + 1                  # @left mid 和它左邊都不是答案，丟掉
    return lo                             # @done lo == hi，就是第一個成立的位置
