def three_sum(nums):
    nums.sort()                               # 先排序，才能用雙指標
    res = []
    for i in range(len(nums) - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            continue                          # 固定的數跳過重複
        left, right = i + 1, len(nums) - 1
        while left < right:
            s = nums[i] + nums[left] + nums[right]
            if s < 0:
                left += 1
            elif s > 0:
                right -= 1
            else:
                res.append([nums[i], nums[left], nums[right]])
                left += 1
                right -= 1
                while left < right and nums[left] == nums[left - 1]:
                    left += 1                 # 找到之後，兩端都跳過重複值
                while left < right and nums[right] == nums[right + 1]:
                    right -= 1
    return res
