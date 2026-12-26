def find_min(nums):
    """旋轉排序陣列（元素不重複）的最小值。

    整個陣列不是升序，但「nums[i] <= nums[-1]」先 False 後 True，一樣能二分。
    """
    lo, hi = 0, len(nums)                 # 判斷在最後一格一定成立，所以答案必在 [0, n-1]
    while lo < hi:                        # @loop 候選區間 [lo, hi) 還沒空
        mid = (lo + hi) // 2              # @mid 看中間
        if nums[mid] <= nums[-1]:         # @check 成立：已經落在右半段（較小的那一段）
            hi = mid                      # @right 最小值在 mid 或更左
        else:
            lo = mid + 1                  # @left mid 還在左半段（較大的那一段），丟掉
    return nums[lo]                       # @done 第一個成立的位置，就是最小值
