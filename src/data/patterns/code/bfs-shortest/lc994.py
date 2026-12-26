from collections import deque


def oranges_rotting(grid):
    m, n = len(grid), len(grid[0])
    q = deque()
    fresh = 0
    for i in range(m):
        for j in range(n):
            if grid[i][j] == 2:
                q.append((i, j, 0))               # 所有腐爛的橘子「同時」當作起點（多源 BFS）
            elif grid[i][j] == 1:
                fresh += 1
    seen = {(i, j) for i, j, _ in q}
    minutes = 0
    while q:
        i, j, d = q.popleft()
        minutes = d
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < m and 0 <= nj < n and grid[ni][nj] == 1 and (ni, nj) not in seen:
                seen.add((ni, nj))
                fresh -= 1
                q.append((ni, nj, d + 1))
    return minutes if fresh == 0 else -1
