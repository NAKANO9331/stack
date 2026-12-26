from collections import deque


def shortest_path_binary_matrix(grid):
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return -1
    dist = [[-1] * n for _ in range(n)]
    dist[0][0] = 1
    q = deque([(0, 0)])
    while q:
        i, j = q.popleft()
        if i == n - 1 and j == n - 1:
            return dist[i][j]
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                ni, nj = i + di, j + dj
                if 0 <= ni < n and 0 <= nj < n and grid[ni][nj] == 0 and dist[ni][nj] < 0:
                    dist[ni][nj] = dist[i][j] + 1
                    q.append((ni, nj))
    return -1
