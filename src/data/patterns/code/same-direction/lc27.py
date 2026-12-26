def remove_element(nums, val):
    slow = 0
    for fast in range(len(nums)):
        if nums[fast] != val:                 # 不是要刪的數，就保留
            nums[slow] = nums[fast]
            slow += 1
    return slow
