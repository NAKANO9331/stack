def find_peak_element(nums):
    lo, hi = 0, len(nums) - 1          # 最後一格沒有右鄰居，視為「一定成立」，所以 hi 設在 n-1
    while lo < hi:
        mid = (lo + hi) // 2           # mid < hi <= n-1，所以 nums[mid + 1] 不會越界
        if nums[mid] > nums[mid + 1]:  # 判斷：比右鄰居大 = 已經在下坡（峰頂在 mid 或更左）
            hi = mid
        else:
            lo = mid + 1               # 還在上坡，右邊一定有峰
    return lo
