def find_min(nums):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] <= nums[-1]:     # 判斷：是否已經落在右半段（≤ 最後一個數）
            hi = mid
        else:
            lo = mid + 1
    return nums[lo]
