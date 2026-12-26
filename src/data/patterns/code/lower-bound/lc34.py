def lower_bound(nums, target):
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] >= target:
            hi = mid
        else:
            lo = mid + 1
    return lo


def search_range(nums, target):
    first = lower_bound(nums, target)            # 第一個 >= target
    if first == len(nums) or nums[first] != target:
        return [-1, -1]                          # 找到的位置不是 target，代表沒有
    last = lower_bound(nums, target + 1) - 1     # 第一個 > target 的前一個（整數所以 +1）
    return [first, last]
