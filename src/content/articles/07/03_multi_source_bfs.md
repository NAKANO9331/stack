---
title: 07-3. 多源 BFS 與狀態空間 BFS
order: 3
description: 多源 BFS 以所有起點同時開始擴展；狀態空間 BFS 以完整狀態作為節點。以 01 Matrix、Shortest Bridge、Sliding Puzzle 與 Open the Lock 為例
tags:
  - grid
  - BFS
  - 多源 BFS
  - 狀態空間
date: '2026-12-06'
draft: false
---

# 多源 BFS 與狀態空間 BFS

[BFS](/articles/08/01_dfs_bfs_cycle) 逐層擴展，因此能求得最少步數。本篇說明兩種延伸：

1. **多源 BFS**：有多個起點，求每個位置到**最近**起點的距離。
2. **狀態空間 BFS**：節點不是格子，而是完整的**狀態**，例如棋盤的配置或密碼鎖的數字。

## 1. 多源 BFS

如果對每個起點各跑一次 BFS，再取最小，太慢。把**所有起點一起放進佇列，距離都設成 0**，然後照常 BFS：這等於多了一個虛擬的「超級起點」，連到所有真正的起點，每個格子第一次被走到的距離，就是離最近起點的距離。

<graph-viz data-id="grid-multibfs"></graph-viz>

```python
from collections import deque

DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def multi_source_distance(rows, cols, sources, blocked=lambda r, c: False):
    """sources 是起點座標列表。回傳 dist[r][c]：到最近起點的最少步數，走不到是 -1。"""
    dist = [[-1] * cols for _ in range(rows)]
    queue = deque()
    for r, c in sources:
        dist[r][c] = 0
        queue.append((r, c))
    while queue:
        x, y = queue.popleft()
        for dx, dy in DIRS4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols and dist[nx][ny] == -1 and not blocked(nx, ny):
                dist[nx][ny] = dist[x][y] + 1
                queue.append((nx, ny))
    return dist
```

### 例題 1：[542. 01 Matrix](https://leetcode.com/problems/01-matrix/)

`mat` 只有 `0` 和 `1`，對每個格子求「到最近的 `0` 的距離」。所有的 `0` 就是起點。

```python
def update_matrix(mat):
    rows, cols = len(mat), len(mat[0])
    sources = [(r, c) for r in range(rows) for c in range(cols) if mat[r][c] == 0]
    return multi_source_distance(rows, cols, sources)
```

### 例題 2：[286. Walls and Gates](https://leetcode.com/problems/walls-and-gates/)（會員題）

`rooms` 裡 `-1` 是牆、`0` 是門、`2147483647`（INF）是空房間。把每個空房間填成「到最近的門的步數」，到不了的保持 INF。起點是所有的門，**牆是障礙**。

```python
INF_ROOM = 2147483647


def walls_and_gates(rooms):
    """原地修改 rooms。"""
    rows, cols = len(rooms), len(rooms[0])
    queue = deque((r, c) for r in range(rows) for c in range(cols) if rooms[r][c] == 0)
    while queue:
        x, y = queue.popleft()
        for dx, dy in DIRS4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols and rooms[nx][ny] == INF_ROOM:
                rooms[nx][ny] = rooms[x][y] + 1       # 同時當作「走過」的標記
                queue.append((nx, ny))
```

### 例題 3：[1162. As Far from Land as Possible](https://leetcode.com/problems/as-far-from-land-as-possible/)

`grid` 裡 `1` 是陸地、`0` 是水。找一個水格，使它到最近陸地的距離**最大**，回傳這個距離；全是陸地或全是水就回傳 `-1`。所有陸地是起點，BFS 最後一層的距離就是答案。

```python
def max_distance(grid):
    n = len(grid)
    sources = [(r, c) for r in range(n) for c in range(n) if grid[r][c] == 1]
    if not sources or len(sources) == n * n:
        return -1
    dist = multi_source_distance(n, n, sources)
    return max(max(row) for row in dist)
```

### 例題 4：[934. Shortest Bridge](https://leetcode.com/problems/shortest-bridge/)

網格裡**恰好有兩座島**（`1`）。最少要把幾個 `0` 變成 `1`，才能連通兩座島？

1. 先用 DFS 找到第一座島，把它所有格子收集起來。
2. 以這座島的所有格子當**多源 BFS 的起點**，逐層往外擴張（走過 `0`）。
3. 第一次碰到另一座島的格子時，已經走過的 `0` 的格數就是答案。

```python
def shortest_bridge(grid):
    n = len(grid)
    island = set()
    start = next((r, c) for r in range(n) for c in range(n) if grid[r][c] == 1)
    stack = [start]
    island.add(start)
    while stack:
        x, y = stack.pop()
        for dx, dy in DIRS4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and grid[nx][ny] == 1 and (nx, ny) not in island:
                island.add((nx, ny))
                stack.append((nx, ny))

    seen = set(island)
    queue = deque((x, y, 0) for x, y in island)
    while queue:
        x, y, d = queue.popleft()
        for dx, dy in DIRS4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and (nx, ny) not in seen:
                if grid[nx][ny] == 1:
                    return d                          # 碰到另一座島：d 就是走過的水格數
                seen.add((nx, ny))
                queue.append((nx, ny, d + 1))
    return -1
```

## 2. 狀態空間 BFS

BFS 不只能在格子上用。只要能定義：

- **狀態**：描述目前情況的資料（要能放進 `set`，通常是字串或元組）。
- **轉移**：從一個狀態一步能到哪些狀態。
- **目標狀態**。

就能把「狀態」當成節點、「一步轉移」當成邊，用 BFS 求最少步數。這是許多「謎題」類題目的通用解法。

模板：

```python
def bfs_states(start, target, next_states):
    """next_states(s) 回傳 s 一步能到的所有狀態。回傳最少步數，到不了是 -1。"""
    if start == target:
        return 0
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        state, steps = queue.popleft()
        for nxt in next_states(state):
            if nxt == target:
                return steps + 1
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, steps + 1))
    return -1
```

### 例題 5：[773. Sliding Puzzle](https://leetcode.com/problems/sliding-puzzle/)

`2 × 3` 的棋盤，有 `1~5` 的數字和一個空格 `0`。每次可以把 `0` 和上下左右相鄰的數字交換。最少幾步能排成 `[[1,2,3],[4,5,0]]`？不可能就回傳 `-1`。

狀態是整個棋盤，用長度 6 的字串表示（由上到下、由左到右）。預先寫好「位置 `i` 的鄰居有哪些」，轉移就是交換 `0` 和鄰居。狀態最多 `6! = 720` 種，很小。

```python
def sliding_puzzle(board):
    start = ''.join(str(v) for row in board for v in row)
    neighbors = {0: (1, 3), 1: (0, 2, 4), 2: (1, 5), 3: (0, 4), 4: (1, 3, 5), 5: (2, 4)}

    def next_states(s):
        z = s.index('0')
        for j in neighbors[z]:
            chars = list(s)
            chars[z], chars[j] = chars[j], chars[z]
            yield ''.join(chars)

    return bfs_states(start, '123450', next_states)
```

### 例題 6：[752. Open the Lock](https://leetcode.com/problems/open-the-lock/)

四位數字的密碼鎖，從 `"0000"` 開始，每一步可以把任意一個轉輪轉 `+1` 或 `-1`（`9` 之後是 `0`，`0` 之前是 `9`）。`deadends` 是一旦轉到就會卡死的數字組合。最少幾步能轉到 `target`？做不到回傳 `-1`。

狀態是四位數字字串，每個狀態有 8 個鄰居。把死亡數字當成**一開始就走過**，BFS 自然不會走進去。

```python
def open_lock(deadends, target):
    dead = set(deadends)
    if '0000' in dead:
        return -1

    def next_states(s):
        for i in range(4):
            d = int(s[i])
            for step in (1, -1):
                nxt = s[:i] + str((d + step) % 10) + s[i + 1:]
                if nxt not in dead:
                    yield nxt

    return bfs_states('0000', target, next_states)
```

## 3. 選擇準則

| 看到的題目 | 起點／節點 |
|---|---|
| 到最近目標的距離 | 多源 BFS：以所有目標作為起點 |
| 多個來源同時擴散（腐爛、火勢、水流） | 多源 BFS，每一層就是一個時間單位 |
| 「棋盤狀態」「密碼」「謎題」 | 狀態空間 BFS |
| 位置之外還有額外資訊（鑰匙、剩餘次數） | 把 `(位置, 額外資訊)` 當成狀態 |

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 多源 BFS（m × n） | O(mn) | O(mn) |
| 狀態空間 BFS | O(狀態數 × 每個狀態的轉移數) | O(狀態數) |

## 5. 常見錯誤

1. **起點沒有一開始就全部入佇列**：改成一個個處理，距離會錯。
2. **多源 BFS 忘了標記起點已走過**：起點被後來的路徑重複更新。
3. **狀態不能放進 `set`**：用 list 當狀態會出錯，要轉成字串或元組。
4. **狀態爆炸**：先估算「狀態總數」，確定在可接受的範圍（例如 `10^4`、`6!`）。
5. **BFS 逐層算時間時，沒有先記下這層的大小**：新加入的節點會被算進同一層。

## 練習

- [542. 01 Matrix](https://leetcode.com/problems/01-matrix/)、[286. Walls and Gates](https://leetcode.com/problems/walls-and-gates/)、[1162. As Far from Land as Possible](https://leetcode.com/problems/as-far-from-land-as-possible/)、[934. Shortest Bridge](https://leetcode.com/problems/shortest-bridge/)、[773. Sliding Puzzle](https://leetcode.com/problems/sliding-puzzle/)、[752. Open the Lock](https://leetcode.com/problems/open-the-lock/)（本篇例題）
- [994. Rotting Oranges](https://leetcode.com/problems/rotting-oranges/)：[第 8 章](/articles/08/01_dfs_bfs_cycle)有完整解答
- [1293. Shortest Path in a Grid with Obstacles Elimination](https://leetcode.com/problems/shortest-path-in-a-grid-with-obstacles-elimination/)：狀態是 `(位置, 剩餘可拆牆次數)`
- 技巧課程：[BFS 最短步數](/patterns/bfs-shortest)

下一篇：[07-4 網格最短路徑](/articles/07/04_shortest_path)，當每一步的成本不一樣。
