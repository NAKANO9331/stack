def min_cost(max_time, edges, passing_fees):
    n = len(passing_fees)
    INF = float("inf")
    # dp[t][v]：恰好花 t 分鐘到達城市 v 的最小費用（每到一個城市要付一次通行費）
    dp = [[INF] * n for _ in range(max_time + 1)]
    dp[0][0] = passing_fees[0]
    for t in range(1, max_time + 1):
        for u, v, w in edges:                     # 無向邊：兩個方向都試
            if w <= t:
                dp[t][v] = min(dp[t][v], dp[t - w][u] + passing_fees[v])
                dp[t][u] = min(dp[t][u], dp[t - w][v] + passing_fees[u])
    ans = min(dp[t][n - 1] for t in range(max_time + 1))
    return -1 if ans == INF else ans
