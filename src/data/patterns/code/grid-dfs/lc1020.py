def num_enclaves(grid):
    grid = [row[:] for row in grid]
    m, n = len(grid), len(grid[0])

    def dfs(i, j):
        if not (0 <= i < m and 0 <= j < n) or grid[i][j] != 1:
            return
        grid[i][j] = 0
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            dfs(i + di, j + dj)

    for i in range(m):                            # 從四條邊界出發，把「走得出去」的陸地全部沉掉
        for j in range(n):
            if i in (0, m - 1) or j in (0, n - 1):
                dfs(i, j)
    return sum(map(sum, grid))                    # 剩下的陸地都是飛地
