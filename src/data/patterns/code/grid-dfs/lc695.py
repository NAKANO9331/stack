def max_area_of_island(grid):
    grid = [row[:] for row in grid]
    m, n = len(grid), len(grid[0])

    def dfs(i, j):
        if not (0 <= i < m and 0 <= j < n) or grid[i][j] != 1:
            return 0
        grid[i][j] = 0
        # 這格算 1，再加上四個方向能擴散到的面積
        return 1 + dfs(i + 1, j) + dfs(i - 1, j) + dfs(i, j + 1) + dfs(i, j - 1)

    return max((dfs(i, j) for i in range(m) for j in range(n)), default=0)
