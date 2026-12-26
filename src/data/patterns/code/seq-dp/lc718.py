def find_length(nums1, nums2):
    n, m = len(nums1), len(nums2)
    dp = [[0] * (m + 1) for _ in range(n + 1)]    # dp[i][j]：以 nums1[i-1]、nums2[j-1] 結尾的最長公共「子陣列」
    best = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if nums1[i - 1] == nums2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                best = max(best, dp[i][j])
            # 不一樣就是 0：子陣列必須連續，所以不能「跳過」
    return best
