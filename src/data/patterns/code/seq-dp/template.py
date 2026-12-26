def lcs(a, b):
    """最長公共子序列的長度。"""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]    # dp[i][j]：a 的前 i 個字、b 的前 j 個字的答案
    for i in range(1, n + 1):                     # @loop 依序看 a 的每個字
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:              # @check 這兩個字一樣嗎？
                dp[i][j] = dp[i - 1][j - 1] + 1   # @match 一樣：兩邊各退一格，答案 + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])   # @skip 不一樣：丟掉其中一邊，取比較好的
    return dp[n][m]                               # @done
