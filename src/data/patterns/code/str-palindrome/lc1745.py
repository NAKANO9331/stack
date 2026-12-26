def check_partitioning(s):
    n = len(s)
    pal = [[False] * n for _ in range(n)]         # pal[i][j]：s[i..j] 是不是回文
    for center in range(2 * n - 1):
        l, r = center // 2, center // 2 + center % 2
        while l >= 0 and r < n and s[l] == s[r]:
            pal[l][r] = True                      # 中心擴展一次，就標記所有以它為中心的回文
            l -= 1
            r += 1
    return any(pal[0][i] and pal[i + 1][j] and pal[j + 1][n - 1]
               for i in range(n - 2) for j in range(i + 1, n - 1))
