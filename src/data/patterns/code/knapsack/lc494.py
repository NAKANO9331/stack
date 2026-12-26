def find_target_sum_ways(nums, target):
    s = sum(nums) + target
    if s < 0 or s % 2:                            # 正數那一堆的和 = (總和 + target) / 2
        return 0
    need = s // 2
    dp = [0] * (need + 1)                         # dp[j]：湊出和 j 的方法數
    dp[0] = 1
    for x in nums:
        for j in range(need, x - 1, -1):          # 仍然是 0/1：每個數用一次，所以由大到小
            dp[j] += dp[j - x]
    return dp[need]
