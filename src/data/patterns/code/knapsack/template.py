def can_partition(nums):
    """能不能把 nums 分成和相等的兩堆？（0/1 背包：每個數只能用一次）"""
    total = sum(nums)
    if total % 2:
        return False
    target = total // 2
    dp = [False] * (target + 1)                   # dp[j]：能不能用某些數湊出和 j
    dp[0] = True                                  # @init 什麼都不選，和是 0
    for x in nums:                                # @loop 依序處理每個物品
        for j in range(target, x - 1, -1):        # @update 從大到小：這樣同一個物品不會被用兩次
            dp[j] = dp[j] or dp[j - x]            # @update 湊得出 j，要嘛本來就湊得出，要嘛湊得出 j − x 再加上 x
    return dp[target]                             # @done
