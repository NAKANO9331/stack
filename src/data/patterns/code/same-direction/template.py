def remove_duplicates(nums):
    """原地刪除有序陣列的重複項，回傳新長度（LC 26）。

    slow 是「下一個要寫入的位置」，fast 負責往前看每個數。
    """
    slow = 0
    for fast in range(len(nums)):                 # @loop fast 一格一格往前看
        if slow == 0 or nums[fast] != nums[slow - 1]:   # @check 這個數和已保留的最後一個不同，才保留
            nums[slow] = nums[fast]               # @write 寫到 slow 的位置
            slow += 1                             # @write slow 往前一格
    return slow                                   # @done slow 就是新長度
