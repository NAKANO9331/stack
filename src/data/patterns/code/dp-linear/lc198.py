def rob(nums):
    prev, cur = 0, 0                              # prev = dp[i-2]，cur = dp[i-1]：只需要前兩個值
    for x in nums:
        prev, cur = cur, max(cur, prev + x)
    return cur
