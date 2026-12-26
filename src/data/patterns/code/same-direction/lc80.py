def remove_duplicates(nums):
    slow = 0
    for fast in range(len(nums)):
        if slow < 2 or nums[fast] != nums[slow - 2]:   # 和已保留的倒數第二個不同，最多保留兩個
            nums[slow] = nums[fast]
            slow += 1
    return slow
