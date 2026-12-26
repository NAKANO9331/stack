def coin_change(coins, amount):
    INF = float("inf")
    dp = [INF] * (amount + 1)                     # dp[j]：湊出金額 j 最少要幾枚
    dp[0] = 0
    for c in coins:
        for j in range(c, amount + 1):            # 完全背包：同一種硬幣能用很多次，所以由小到大
            dp[j] = min(dp[j], dp[j - c] + 1)
    return -1 if dp[amount] == INF else dp[amount]
