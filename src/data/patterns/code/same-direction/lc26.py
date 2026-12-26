def remove_duplicates(nums):
    slow = 0
    for fast in range(len(nums)):
        if slow == 0 or nums[fast] != nums[slow - 1]:   # 和已保留的最後一個不同
            nums[slow] = nums[fast]
            slow += 1
    return slow
