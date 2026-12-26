def min_distance(word1, word2):
    n, m = len(word1), len(word2)
    dp = [[0] * (m + 1) for _ in range(n + 1)]    # dp[i][j]：word1 前 i 個字變成 word2 前 j 個字的最少操作
    for i in range(n + 1):
        dp[i][0] = i                              # 全部刪掉
    for j in range(m + 1):
        dp[0][j] = j                              # 全部插入
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if word1[i - 1] == word2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]       # 一樣，不用操作
            else:
                dp[i][j] = 1 + min(dp[i - 1][j - 1],   # 替換
                                   dp[i - 1][j],       # 刪除
                                   dp[i][j - 1])       # 插入
    return dp[n][m]
