---
title: 08-7. 最短路徑怎麼選：決策流程、0-1 BFS 與 DAG 最短路徑
order: 7
description: 把 BFS、Dijkstra、Bellman-Ford、Floyd 放在一起比較，再補上兩個常被忽略的特例：權重只有 0 和 1，以及有向無環圖
tags:
  - graph
  - 最短路徑
  - 0-1 BFS
  - DAG
date: '2026-12-06'
draft: false
---

# 最短路徑怎麼選：決策流程、0-1 BFS 與 DAG 最短路徑

這一篇不介紹全新的大演算法，而是把前面學過的方法放在一起，再補兩個**比 Dijkstra 更簡單、更快**的特例。看到最短路徑題目時，先問下面四個問題，答案就決定用哪一種。

## 1. 決策流程

| 先問自己 | 答案 | 用這個 |
|---|---|---|
| 每條邊的成本一樣嗎？ | 一樣（或求邊數） | [BFS](/articles/08/01_dfs_bfs_cycle) |
| 邊的權重只有 0 和 1 嗎？ | 是 | 0-1 BFS（本篇） |
| 圖是有向無環圖（DAG）嗎？ | 是 | 拓撲順序上 DP（本篇），可以有負權重 |
| 有負權重，或限制最多走 k 條邊？ | 是 | [Bellman-Ford / SPFA](/articles/08/05_bellman_ford) |
| 要的是任兩點之間，且點很少？ | 是 | [Floyd-Warshall](/articles/08/06_floyd_warshall) |
| 以上都不是（單一起點、權重非負） | — | [Dijkstra](/articles/08/04_dijkstra) |

幾個容易搞混的點：

- **「最少步數」和「最小成本」是不同的問題。** 每步成本相同才是 BFS；成本不同要看權重。
- **Dijkstra 不是「比較快的 Bellman-Ford」**，它們的前提不同：Dijkstra 要求權重非負。
- **限制步數**（最多 k 站）要用 Bellman-Ford 的「每輪複製」，不能硬套 Dijkstra。
- 如果「狀態」比節點多（例如「所在位置 + 剩餘油量」），把**狀態**當成節點再套上面的流程。

| 演算法 | 時間 | 負權重 | 負環偵測 | 範圍 |
|---|---|---|---|---|
| BFS | O(V + E) | 不適用 | — | 單源，成本一致 |
| 0-1 BFS | O(V + E) | 只有 0/1 | — | 單源 |
| DAG 上 DP | O(V + E) | 可以 | 不需要（無環） | 單源 |
| Dijkstra | O((V + E) log V) | **不行** | — | 單源 |
| Bellman-Ford | O(V · E) | 可以 | 可以 | 單源 |
| SPFA | 平均快，最壞 O(V · E) | 可以 | 可以 | 單源 |
| Floyd-Warshall | O(V³) | 可以 | 看對角線 | 全部點對 |

## 2. 0-1 BFS：權重只有 0 和 1

[Dijkstra](/articles/08/04_dijkstra) 的堆是用來「每次拿出距離最小的點」。當權重只有 0 或 1 時，可以用一個**雙端佇列**取代堆：

- 權重 0 的邊：走過去的成本沒變，**放到佇列前面**（立刻處理）。
- 權重 1 的邊：成本多 1，**放到佇列後面**。

這樣佇列裡的距離永遠是「由小到大、最多差 1」，等於不用堆也能維持「先處理距離小的」。

```python
from collections import deque


def zero_one_bfs(graph, start):
    """graph[u] 是 [(v, w), ...]，w 只能是 0 或 1。"""
    INF = float('inf')
    dist = [INF] * len(graph)
    dist[start] = 0
    dq = deque([start])
    while dq:
        u = dq.popleft()
        for v, w in graph[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                if w == 0:
                    dq.appendleft(v)
                else:
                    dq.append(v)
    return dist
```

一個節點可能被放進佇列多次（距離被更新），但每條邊最多讓距離改善有限次，整體仍是 **O(V + E)**。

### 例題：[1368. Minimum Cost to Make at Least One Valid Path in a Grid](https://leetcode.com/problems/minimum-cost-to-make-at-least-one-valid-path-in-a-grid/)

網格每一格有一個箭頭：`1` 向右、`2` 向左、`3` 向下、`4` 向上。你從左上角出發，沿著箭頭走。**每個格子的箭頭可以改一次，花費 1**。求要讓左上角能走到右下角的最小花費。

把格子當節點：從 `(r, c)` 走到它箭頭指的那一格，成本 `0`；走到其他三個方向的鄰格，要先改箭頭，成本 `1`。權重只有 0 和 1，正是 0-1 BFS。

```python
def min_cost_valid_path(grid):
    rows, cols = len(grid), len(grid[0])
    dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]       # 對應箭頭 1、2、3、4
    INF = float('inf')
    dist = [[INF] * cols for _ in range(rows)]
    dist[0][0] = 0
    dq = deque([(0, 0)])
    while dq:
        r, c = dq.popleft()
        for k, (dr, dc) in enumerate(dirs):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                continue
            w = 0 if grid[r][c] == k + 1 else 1
            if dist[r][c] + w < dist[nr][nc]:
                dist[nr][nc] = dist[r][c] + w
                if w == 0:
                    dq.appendleft((nr, nc))
                else:
                    dq.append((nr, nc))
    return dist[rows - 1][cols - 1]
```

## 3. DAG 最短路徑：照拓撲順序走一遍

如果圖**沒有環**，就不需要堆，也不需要反覆鬆弛：把節點依[拓撲順序](/articles/08/03_topological_sort)排好，**依序處理每個節點，鬆弛它的出邊**。因為排在前面的點不會被後面的點影響，每個節點處理時，它的 `dist` 已經是最終答案。

這個做法 **O(V + E)**，而且**權重可以是負的**（沒有環，所以也沒有負環的問題）。把 `min` 換成 `max`，就是 DAG 上的**最長路徑**（例如 [2050 Parallel Courses III](/articles/08/03_topological_sort)）。

```python
def dag_shortest_path(n, edges, start):
    """edges 是 (u, v, w)，圖必須無環。權重可以是負數。"""
    INF = float('inf')
    graph = [[] for _ in range(n)]
    indeg = [0] * n
    for u, v, w in edges:
        graph[u].append((v, w))
        indeg[v] += 1

    dist = [INF] * n
    dist[start] = 0
    queue = deque(i for i in range(n) if indeg[i] == 0)
    while queue:
        u = queue.popleft()
        for v, w in graph[u]:
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
    return dist
```

注意即使 `dist[u]` 是 ∞（從起點到不了），也要照樣把 `indeg[v]` 減 1，否則後面的節點入度永遠不會變 0，整個流程會卡住。

## 4. 選錯的後果

| 錯誤選擇 | 會發生什麼 |
|---|---|
| 有負權重卻用 Dijkstra | 結果可能錯，而且不會有任何錯誤訊息 |
| 邊權重不同卻用 BFS | 得到「邊數最少」，不是「成本最小」 |
| 限制步數卻用 Dijkstra | 可能選到步數超過的路線 |
| 稀疏的大圖用 Floyd | O(V³) 逾時 |
| 權重只有 0/1 卻用 Dijkstra | 結果正確，只是多了不必要的 log |

## 5. 例題：把方法套到狀態上

最短路徑題目常常不直接給圖，而是給一組規則。這時**先決定「節點是什麼」**：

- [787. Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/)：限制步數 → [Bellman-Ford 每輪複製](/articles/08/05_bellman_ford)，或者把「（城市, 已搭幾班）」當成節點。
- [1631. Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/)：成本是「最大高度差」→ 改過的 [Dijkstra](/articles/08/04_dijkstra)。
- [1368. Minimum Cost to Make at Least One Valid Path in a Grid](https://leetcode.com/problems/minimum-cost-to-make-at-least-one-valid-path-in-a-grid/)：權重只有 0/1 → 0-1 BFS（本篇）。

## 練習

- [1368. Minimum Cost to Make at Least One Valid Path in a Grid](https://leetcode.com/problems/minimum-cost-to-make-at-least-one-valid-path-in-a-grid/)（本篇例題）
- [1091. Shortest Path in Binary Matrix](https://leetcode.com/problems/shortest-path-in-binary-matrix/)：BFS
- [2290. Minimum Obstacle Removal to Reach Corner](https://leetcode.com/problems/minimum-obstacle-removal-to-reach-corner/)：0-1 BFS 的標準題
- 技巧課程：[最短路徑主題](/patterns/topic/shortest-path)

下一篇：[08-8 強連通分量](/articles/08/08_scc_tarjan)，回到沒有權重的有向圖，問「哪些點可以互相走到」。
