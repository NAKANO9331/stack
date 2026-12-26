def rob(nums):
    """打家劫舍：相鄰的房子不能同時偷，最多能偷多少？"""
    n = len(nums)
    dp = [0] * (n + 1)                            # dp[i]：只考慮前 i 間房，最多能偷多少
    if n:
        dp[1] = nums[0]                           # @base 只有一間房：直接偷（0 間房是 0）
    for i in range(2, n + 1):                     # @loop 依序算「前 i 間房」
        dp[i] = max(dp[i - 1], dp[i - 2] + nums[i - 1])   # @transition 不偷第 i 間，或偷它（上一間就不能偷）
    return dp[n]                                  # @done
