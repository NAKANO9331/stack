---
title: 08-1. DFS 與 BFS：遍歷、最少步數與找環
order: 1
description: 兩種走遍整張圖的方法，什麼時候用哪一種，以及用它們數連通塊、找環、算最少步數
tags:
  - graph
  - DFS
  - BFS
  - 環偵測
date: '2026-12-06'
draft: false
---

# DFS 與 BFS：遍歷、最少步數與找環

**遍歷**要做的事只有一件：把從起點能走到的每個節點**恰好拜訪一次**。為了不重複走，需要一個 `visited` 記號；兩種遍歷的差別，只在於「下一個要拜訪誰」這件事用什麼資料結構決定。

| | BFS（廣度優先） | DFS（深度優先） |
|---|---|---|
| 資料結構 | 佇列（先進先出） | 堆疊或遞迴（後進先出） |
| 走法 | 一層一層往外擴 | 一路走到底，走不下去才回頭 |
| 最擅長 | **無權圖的最少步數** | 連通分量、找環、列舉路徑、之後的拓撲排序與 Tarjan |
| 時間 | O(V + E) | O(V + E) |

## 1. BFS：一層一層往外擴

BFS 先拜訪距離起點 1 步的所有節點，再拜訪 2 步的，依此類推。所以**第一次走到某個節點的那一刻，用的就是最少步數**。

<graph-viz data-id="bfs-order"></graph-viz>

```python
from collections import deque


def bfs_dist(graph, start):
    """graph 是鄰接表。回傳每個節點到 start 的最少邊數，走不到的是 -1。"""
    dist = [-1] * len(graph)
    dist[start] = 0
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if dist[v] == -1:          # 還沒看過
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist
```

**為什麼最少？** 佇列裡的節點永遠依距離由小到大排列（先全部是距離 d 的，後面才是 d+1 的），所以先被取出的節點，距離一定不比後取出的大。

> 重點：`dist[v]`（也就是 visited）要在**放進佇列的當下**就設定，不是等取出來才設定，否則同一個節點會被重複放進佇列很多次。

## 2. DFS：一路走到底

DFS 沿著一條路一直走，走到沒有新節點可去才退回上一個節點，換另一條路。

<graph-viz data-id="dfs-order"></graph-viz>

遞迴寫法最直覺：

```python
def dfs_order(graph, start):
    seen = [False] * len(graph)
    order = []

    def dfs(u):
        seen[u] = True
        order.append(u)               # 第一次走到 u
        for v in graph[u]:
            if not seen[v]:
                dfs(v)

    dfs(start)
    return order
```

Python 的遞迴深度預設只有約 1000 層，節點一多、圖又像一條長鏈時會直接報錯。這時改成自己管堆疊：

```python
def dfs_iterative(graph, start):
    seen = [False] * len(graph)
    order = []
    stack = [start]
    while stack:
        u = stack.pop()
        if seen[u]:
            continue
        seen[u] = True
        order.append(u)
        for v in reversed(graph[u]):  # 反過來放，拜訪順序才會和遞迴版一樣
            if not seen[v]:
                stack.append(v)
    return order
```

兩個版本走出來的順序相同，差別只在「遞迴交給系統管、迭代自己管」。

## 3. 連通分量：圖有幾塊

無向圖中，從一個沒看過的節點出發走完它能到的全部節點，就是一個連通分量。外層迴圈找下一個沒看過的起點，走幾次就是幾塊。

```python
def count_components(n, edges):
    graph = [[] for _ in range(n)]
    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)

    seen = [False] * n
    count = 0
    for s in range(n):
        if seen[s]:
            continue
        count += 1                     # 發現新的一塊
        seen[s] = True
        stack = [s]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
    return count
```

順便得到一個常用判斷：**`n` 個節點的圖是不是樹**（[LeetCode 261](https://leetcode.com/problems/graph-valid-tree/)）。樹要「連通且恰好 `n − 1` 條邊」：

```python
def valid_tree(n, edges):
    return len(edges) == n - 1 and count_components(n, edges) == 1
```

## 4. 找環

### 無向圖

在無向圖裡，從 `u` 走到 `v` 之後，邊 `v—u` 會再看到一次，這不算環。真正的環是：**走到一個已經看過的節點，而且不是剛剛走進來的那條邊**。所以要記錄「是從哪一條邊走進來的」，用邊的編號而不是用父節點，這樣兩個節點之間有重複邊時也能判斷正確。

```python
def has_cycle_undirected(n, edges):
    graph = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        graph[u].append((v, i))
        graph[v].append((u, i))

    seen = [False] * n
    for s in range(n):
        if seen[s]:
            continue
        seen[s] = True
        stack = [(s, -1)]              # (節點, 走進這個節點的邊編號)
        while stack:
            u, via = stack.pop()
            for v, i in graph[u]:
                if i == via:
                    continue           # 剛剛走來的那條邊，不算
                if seen[v]:
                    return True        # 用另一條邊走到看過的點 → 環
                seen[v] = True
                stack.append((v, i))
    return False
```

有個更短的判斷可以交叉驗證：無向圖有環，當且僅當 `邊數 > 節點數 − 連通分量數`（森林最多只有這麼多邊）。

### 有向圖：三色標記

有向圖裡，「走到看過的點」不一定是環（可能只是另一條路走到同一個終點）。要判斷的是：**走到的點，現在還在目前這條遞迴路徑上**。所以用三種狀態：

- 白：還沒走過
- 灰：正在處理（在目前的遞迴路徑上）
- 黑：已經處理完

走到灰色節點就代表繞回了自己的祖先，有環。走到黑色節點是安全的。

```python
def has_cycle_directed(n, edges):
    graph = [[] for _ in range(n)]
    for u, v in edges:
        graph[u].append(v)

    WHITE, GRAY, BLACK = 0, 1, 2
    color = [WHITE] * n

    def dfs(u):
        color[u] = GRAY
        for v in graph[u]:
            if color[v] == GRAY:
                return True
            if color[v] == WHITE and dfs(v):
                return True
        color[u] = BLACK
        return False

    return any(color[s] == WHITE and dfs(s) for s in range(n))
```

> 有向圖有沒有環，也是[拓撲排序](/articles/08/03_topological_sort)能不能排完的判斷依據。

## 5. 網格也是圖

網格上的格子是節點，上下左右相鄰的格子之間有邊，不需要真的建圖，直接用座標加方向就能「找鄰居」。

### 例題 1：[200. Number of Islands](https://leetcode.com/problems/number-of-islands/)

`'1'` 是陸地，`'0'` 是水，上下左右相連的陸地算同一座島，問有幾座島。這就是「數連通塊」。把走過的陸地直接改成 `'0'`，就不需要另外的 `visited`。

```python
def num_islands(grid):
    if not grid:
        return 0
    rows, cols = len(grid), len(grid[0])
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != '1':
                continue
            count += 1
            grid[r][c] = '0'           # 沉島：改掉就等於標記走過
            stack = [(r, c)]
            while stack:
                x, y = stack.pop()
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == '1':
                        grid[nx][ny] = '0'
                        stack.append((nx, ny))
    return count
```

這個寫法會修改輸入。如果不想動輸入，另外開一個 `seen` 二維陣列即可。

### 例題 2：[994. Rotting Oranges](https://leetcode.com/problems/rotting-oranges/)

格子裡 `0` 是空、`1` 是新鮮橘子、`2` 是爛橘子。每分鐘，爛橘子會讓上下左右相鄰的新鮮橘子也爛掉。問全部爛掉要幾分鐘，做不到回傳 `-1`。

這是**多源 BFS**：一開始把所有爛橘子一起放進佇列當第 0 層，BFS 每擴一層就是過了一分鐘。

```python
from collections import deque


def oranges_rotting(grid):
    rows, cols = len(grid), len(grid[0])
    queue = deque()
    fresh = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 2:
                queue.append((r, c))
            elif grid[r][c] == 1:
                fresh += 1

    minutes = 0
    while queue and fresh:
        for _ in range(len(queue)):    # 這一層全部處理完，才算過了一分鐘
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    fresh -= 1
                    queue.append((nr, nc))
        minutes += 1
    return minutes if fresh == 0 else -1
```

## 6. 列舉所有路徑

### 例題 3：[797. All Paths From Source to Target](https://leetcode.com/problems/all-paths-from-source-to-target/)

給一張有向無環圖（`graph[i]` 是 `i` 能直接走到的節點），列出從 `0` 到 `n − 1` 的所有路徑。因為沒有環，不需要 `visited`，直接 DFS 並在回頭時把節點從路徑拿掉（回溯）。

```python
def all_paths_source_target(graph):
    target = len(graph) - 1
    result, path = [], [0]

    def dfs(u):
        if u == target:
            result.append(path[:])     # 要複製一份，path 之後還會被改動
            return
        for v in graph[u]:
            path.append(v)
            dfs(v)
            path.pop()                 # 回溯

    dfs(0)
    return result
```

這種題目輸出本身就可能很大（路徑數量可以是指數級），複雜度要看輸出的大小，不是 O(V + E)。

## 7. 怎麼選

- 要**最少步數**（每步成本相同）→ BFS。
- 要**所有可能**、**判斷有沒有**、**找環**、**需要進入／離開的時間點** → DFS。
- 兩者都行時（只是走遍、數連通塊）→ 選你寫起來比較不容易錯的。網格很大、遞迴會爆的時候用 BFS 或迭代 DFS。
- 邊有不同的權重、要最小總成本 → 不是 BFS，看 [Dijkstra](/articles/08/04_dijkstra)。

## 8. 常見錯誤

1. **BFS 取出才標記 visited**：同一個節點被重複入佇列，輕則變慢，重則逾時。
2. **無向圖忘了加反向邊**：建圖時 `u→v` 和 `v→u` 都要加。
3. **無向圖找環時把「回到父節點」當成環**：要排除走進來的那條邊。
4. **有向圖拿「看過」當成環的判斷**：必須區分「正在處理（灰）」和「已處理完（黑）」。
5. **DFS 收集路徑時忘了複製**：`result.append(path)` 會讓所有答案共用同一個串列。
6. **多源 BFS 一層一層算時間**：要先記下這一層的大小再迴圈，不然新加進來的節點會被算進同一分鐘。

## 練習

- [200. Number of Islands](https://leetcode.com/problems/number-of-islands/)、[994. Rotting Oranges](https://leetcode.com/problems/rotting-oranges/)、[797. All Paths From Source to Target](https://leetcode.com/problems/all-paths-from-source-to-target/)（本篇例題）
- [207. Course Schedule](https://leetcode.com/problems/course-schedule/)：有向圖找環，下一步學拓撲排序
- [1091. Shortest Path in Binary Matrix](https://leetcode.com/problems/shortest-path-in-binary-matrix/)：八個方向的 BFS 最短路徑
- 技巧課程：[網格 DFS（連通區塊）](/patterns/grid-dfs)、[BFS 最短步數](/patterns/bfs-shortest)

下一篇：[08-2 並查集](/articles/08/02_union_find)，處理「邊一直加進來、隨時問兩點連不連通」的情況。
