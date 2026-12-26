def num_islands(grid):
    """網格裡有幾個島？（上下左右相連的 "1" 算同一個島）"""
    grid = [row[:] for row in grid]               # 複製一份，因為我們會把走過的格子「沉掉」
    m, n = len(grid), len(grid[0])

    def dfs(i, j):
        if not (0 <= i < m and 0 <= j < n) or grid[i][j] != "1":
            return                                # 出界、或不是陸地：不用處理
        grid[i][j] = "0"                          # @sink 沉掉這格，等於標記「走過了」，不會再被走第二次
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):   # @spread 往上下左右擴散
            dfs(i + di, j + dj)

    count = 0
    for i in range(m):                            # @loop 逐格掃描整個網格
        for j in range(n):
            if grid[i][j] == "1":                 # @check 遇到還沒走過的陸地
                count += 1                        # @count 發現一座新的島
                dfs(i, j)                         # 把整座島沉掉
    return count                                  # @done
