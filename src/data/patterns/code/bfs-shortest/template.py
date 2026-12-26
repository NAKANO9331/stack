from collections import deque


def shortest_path_binary_matrix(grid):
    """0 可走、1 是牆；八個方向都能走。從左上角走到右下角，最短要經過幾格？沒路回 −1。"""
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return -1
    dist = [[-1] * n for _ in range(n)]           # dist = −1 代表還沒走到過
    dist[0][0] = 1
    q = deque([(0, 0)])
    while q:                                      # @loop 佇列還有格子，就繼續
        i, j = q.popleft()                        # @pop 取出隊首：離起點最近的一格
        if i == n - 1 and j == n - 1:
            return dist[i][j]                     # @done 第一次走到終點，一定是最短的
        for di in (-1, 0, 1):                     # @expand 看八個方向的鄰居
            for dj in (-1, 0, 1):
                ni, nj = i + di, j + dj
                if 0 <= ni < n and 0 <= nj < n and grid[ni][nj] == 0 and dist[ni][nj] < 0:
                    dist[ni][nj] = dist[i][j] + 1
                    q.append((ni, nj))            # @push 新走到的格子，距離 + 1，排進隊尾
    return -1
