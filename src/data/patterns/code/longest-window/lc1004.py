def longest_ones(nums, k):
    zeros = 0                         # 視窗內 0 的個數
    left = best = 0
    for right, x in enumerate(nums):
        if x == 0:
            zeros += 1                # 右端進
        while zeros > k:              # 0 太多 = 不合法
            if nums[left] == 0:
                zeros -= 1            # 左端出
            left += 1
        best = max(best, right - left + 1)
    return best
