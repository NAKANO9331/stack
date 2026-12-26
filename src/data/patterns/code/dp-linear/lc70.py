def climb_stairs(n):
    a, b = 1, 1                                   # dp[0]、dp[1]
    for _ in range(n - 1):
        a, b = b, a + b                           # dp[i] = dp[i-1] + dp[i-2]
    return b
