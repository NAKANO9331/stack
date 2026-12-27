---
title: 07-4. 網格最短路徑
order: 4
description: 處理成本不一致的網格：Dijkstra 及其變形、二分搜尋與 BFS、0-1 BFS，以及包含額外資訊的狀態搜尋
tags:
  - grid
  - 最短路徑
  - Dijkstra
  - 二分搜尋
  - 0-1 BFS
date: '2026-12-06'
draft: false
---

# 網格最短路徑

[上一篇](/articles/07/03_multi_source_bfs)的 BFS 假設**每一步成本相同**。不符合此假設的情況有三種：

1. **每格（或每步）的成本不同**，要總成本最小 → [Dijkstra](/articles/08/04_dijkstra)。
2. 「成本」不是加總，而是**路徑上的最大值（最小化）或最小值（最大化）** → Dijkstra 變形，或二分搜尋 + BFS。
3. 位置之外還有額外限制 → 把額外資訊放進狀態。

沒有負權重時，Dijkstra 的核心不變：每次取出目前「代價最小」的格子，它的代價就確定了。只是「代價如何往下一格傳遞」可以換。

## 1. 最小化路徑上的最大值

### 例題 1：[778. Swim in Rising Water](https://leetcode.com/problems/swim-in-rising-water/)

`grid[r][c]` 是這格的「水位門檻」：時間 `t` 時水位是 `t`，只有水位**不低於**兩個相鄰格子的高度時，才能游過去。從左上走到右下，最少要等到時間幾？

走一條路徑所需的時間，是**路徑上所有格子高度的最大值**（水位要夠高才能經過最高的那格）。要最小化這個最大值。

Dijkstra 變形：堆積裡存「走到這格的最大高度」，往下一格時代價是 `max(目前代價, 下一格的高度)`。

```python
import heapq


def swim_in_water(grid):
    n = len(grid)
    best = [[float('inf')] * n for _ in range(n)]
    best[0][0] = grid[0][0]
    heap = [(grid[0][0], 0, 0)]
    while heap:
        t, x, y = heapq.heappop(heap)
        if t > best[x][y]:
            continue
        if (x, y) == (n - 1, n - 1):
            return t
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n:
                nt = max(t, grid[nx][ny])
                if nt < best[nx][ny]:
                    best[nx][ny] = nt
                    heapq.heappush(heap, (nt, nx, ny))
    return -1
```

### 替代解法：二分搜尋與 BFS

「最小化最大值」還有一個很常用的想法：**答案有單調性**。如果門檻 `T` 夠大能走通，那更大的門檻也必定能走通。所以可以對答案二分搜尋：給定 `T`，用 BFS 檢查「只走高度 ≤ `T` 的格子，能不能從起點到終點」。

```python
from collections import deque


def reachable_under(grid, limit):
    """只走高度 <= limit 的格子，能不能從左上走到右下？"""
    n = len(grid)
    if grid[0][0] > limit:
        return False
    seen = {(0, 0)}
    queue = deque([(0, 0)])
    while queue:
        x, y = queue.popleft()
        if (x, y) == (n - 1, n - 1):
            return True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and (nx, ny) not in seen and grid[nx][ny] <= limit:
                seen.add((nx, ny))
                queue.append((nx, ny))
    return False


def swim_in_water_binary(grid):
    lo = max(grid[0][0], grid[-1][-1])
    hi = max(max(row) for row in grid)
    while lo < hi:
        mid = (lo + hi) // 2
        if reachable_under(grid, mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

兩種做法的選擇：Dijkstra 是 `O(N² log N)`、不需要猜答案範圍；二分搜尋 + BFS 是 `O(N² log(最大高度))`，概念簡單，**當「檢查某個門檻能不能通過」比「直接算最佳路徑」容易寫時**特別適用。

### 例題 2：[1631. Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/) 的二分搜尋解法

[第 8 章](/articles/08/04_dijkstra)用 Dijkstra 做過這題。這裡用二分搜尋 + BFS：給定體力上限 `limit`，只走「高度差不超過 `limit`」的相鄰格子，能不能到終點？

```python
def minimum_effort_binary(heights):
    rows, cols = len(heights), len(heights[0])

    def ok(limit):
        seen = {(0, 0)}
        queue = deque([(0, 0)])
        while queue:
            x, y = queue.popleft()
            if (x, y) == (rows - 1, cols - 1):
                return True
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if (0 <= nx < rows and 0 <= ny < cols and (nx, ny) not in seen
                        and abs(heights[nx][ny] - heights[x][y]) <= limit):
                    seen.add((nx, ny))
                    queue.append((nx, ny))
        return False

    lo, hi = 0, max(max(row) for row in heights) - min(min(row) for row in heights)
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

## 2. 最大化路徑上的最小值

### 例題 3：[1102. Path With Maximum Minimum Value](https://leetcode.com/problems/path-with-maximum-minimum-value/)（會員題）

從左上走到右下（四個方向），一條路徑的「分數」是**路徑上所有格子的最小值**。求最大的分數。

這是上面的反面：最大化「最小值」。Dijkstra 變形用**最大堆積**（Python 存負數），代價是 `min(目前分數, 下一格的值)`。

```python
def maximum_minimum_path(grid):
    rows, cols = len(grid), len(grid[0])
    best = [[-1] * cols for _ in range(rows)]
    best[0][0] = grid[0][0]
    heap = [(-grid[0][0], 0, 0)]
    while heap:
        neg, x, y = heapq.heappop(heap)
        score = -neg
        if score < best[x][y]:
            continue
        if (x, y) == (rows - 1, cols - 1):
            return score
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols:
                ns = min(score, grid[nx][ny])
                if ns > best[nx][ny]:
                    best[nx][ny] = ns
                    heapq.heappush(heap, (-ns, nx, ny))
    return -1
```

## 3. 0-1 BFS：成本僅為 0 或 1

### 例題 4：[2290. Minimum Obstacle Removal to Reach Corner](https://leetcode.com/problems/minimum-obstacle-removal-to-reach-corner/)

`grid` 裡 `0` 是空格、`1` 是障礙。從左上走到右下，最少要移除幾個障礙？

走進空格成本 0，走進障礙成本 1，權重只有 0 和 1，用[雙端佇列的 0-1 BFS](/articles/08/07_shortest_path_choice)：成本 0 放前面，成本 1 放後面。

```python
def minimum_obstacles(grid):
    rows, cols = len(grid), len(grid[0])
    INF = float('inf')
    dist = [[INF] * cols for _ in range(rows)]
    dist[0][0] = grid[0][0]
    dq = deque([(0, 0)])
    while dq:
        x, y = dq.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols:
                w = grid[nx][ny]
                if dist[x][y] + w < dist[nx][ny]:
                    dist[nx][ny] = dist[x][y] + w
                    if w == 0:
                        dq.appendleft((nx, ny))
                    else:
                        dq.append((nx, ny))
    return dist[rows - 1][cols - 1]
```

## 4. 包含額外狀態的最短路徑

### 例題 5：[1293. Shortest Path in a Grid with Obstacles Elimination](https://leetcode.com/problems/shortest-path-in-a-grid-with-obstacles-elimination/)

`grid` 裡 `0` 是空格、`1` 是障礙。最多可以移除 `k` 個障礙。求從左上走到右下的最少步數，做不到回傳 `-1`。

同一個格子，「還剩幾次拆牆機會」不同，後面能走的路也不同。所以**狀態是 `(r, c, 剩餘拆牆次數)`**，每一步成本都是 1，用 BFS。

```python
def shortest_path_obstacles(grid, k):
    rows, cols = len(grid), len(grid[0])
    if rows == 1 and cols == 1:
        return 0
    start = (0, 0, k)
    seen = {start}
    queue = deque([(0, 0, k, 0)])
    while queue:
        x, y, left, steps = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < rows and 0 <= ny < cols):
                continue
            nleft = left - grid[nx][ny]
            if nleft < 0 or (nx, ny, nleft) in seen:
                continue
            if (nx, ny) == (rows - 1, cols - 1):
                return steps + 1
            seen.add((nx, ny, nleft))
            queue.append((nx, ny, nleft, steps + 1))
    return -1
```

## 5. 選擇準則

| 題目問什麼 | 用這個 |
|---|---|
| 每步成本一樣 | BFS |
| 成本只有 0 和 1 | 0-1 BFS |
| 路徑成本是各格相加 | Dijkstra |
| 路徑成本是**最大值**要最小、或**最小值**要最大 | Dijkstra 變形，或二分搜尋 + BFS |
| 位置之外還有資源限制 | 狀態 BFS（或狀態 Dijkstra） |
| 有負權重、限制步數 | 看[第 8 章](/articles/08/05_bellman_ford) |

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| Dijkstra 及其變形 | O(mn log(mn)) | O(mn) |
| 二分搜尋與 BFS | O(mn log R) | O(mn) |
| 0-1 BFS | O(mn) | O(mn) |
| 包含 k 種額外狀態 | O(mn · k) | O(mn · k) |

## 7. 常見錯誤

1. **Dijkstra 變形的「合併」不單調**：代價往下傳遞時，不能因為走更遠而變好。`max`、`min`、加法（非負）都滿足，隨意的公式不行。
2. **二分搜尋的邊界寫錯**：用「能走通就縮小 `hi`」的模板，並確認初始 `hi` 必定可行。
3. **狀態 BFS 漏掉額外資訊**：只用 `(r, c)` 當 `seen`，會把「剩餘次數較少」的狀態誤當成已經走過。
4. **0-1 BFS 把成本 0 放到後面**：結果會錯。
5. **把最大最小問題當加總**：先確認題目的「成本」如何定義。

## 練習

- [778. Swim in Rising Water](https://leetcode.com/problems/swim-in-rising-water/)、[1631. Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/)、[1102. Path With Maximum Minimum Value](https://leetcode.com/problems/path-with-maximum-minimum-value/)、[2290. Minimum Obstacle Removal to Reach Corner](https://leetcode.com/problems/minimum-obstacle-removal-to-reach-corner/)、[1293. Shortest Path in a Grid with Obstacles Elimination](https://leetcode.com/problems/shortest-path-in-a-grid-with-obstacles-elimination/)（本篇例題）
- [1091. Shortest Path in Binary Matrix](https://leetcode.com/problems/shortest-path-in-binary-matrix/)：八方向 BFS
- [1368. Minimum Cost to Make at Least One Valid Path in a Grid](https://leetcode.com/problems/minimum-cost-to-make-at-least-one-valid-path-in-a-grid/)：[第 8 章](/articles/08/07_shortest_path_choice)的 0-1 BFS
- 技巧課程：[Dijkstra](/patterns/dijkstra)、[BFS 最短步數](/patterns/bfs-shortest)

回到[網格圖總覽](/articles/07/00_introduction)，再看一次「問題 → 方法」的地圖。
