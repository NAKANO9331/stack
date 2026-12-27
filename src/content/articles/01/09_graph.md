---
title: 01-9. 圖的表示法與基本走訪
order: 9
description: 比較鄰接矩陣、鄰接表與邊列表，說明由輸入建圖、計算度數，以及 BFS 與 DFS 走訪
tags:
  - 圖
  - 鄰接表
  - BFS
  - DFS
date: '2026-12-06'
draft: false
---

# 圖的表示法與基本走訪

**圖** = 節點（vertex）＋邊（edge）。樹、鏈結串列都是圖的特例。社交網路、地圖、課程先修關係與網頁連結皆可表示為圖。

- **有向／無向**：邊有沒有方向。
- **帶權／無權**：邊上有沒有數字（距離、成本）。
- **稀疏／稠密**：邊數遠小於或接近 `V²`。

本篇說明表示法與基本走訪，完整的圖論內容見[第 8 章](/articles/08/00_introduction)。

## 1. 三種表示法

| 表示 | 空間 | 查「u、v 有沒有邊」 | 列出 u 的鄰居 | 適合 |
|---|---|---|---|---|
| 鄰接矩陣 `g[u][v]` | O(V²) | O(1) | O(V) | 點少、稠密 |
| 鄰接表 `g[u] = [v, …]` | O(V + E) | O(度數) | O(度數) | **大多數情況** |
| 邊列表 `[(u, v), …]` | O(E) | O(E) | O(E) | 需要整批處理邊（排序、Kruskal） |

```python
def to_matrix(n, edges, directed=False):
    g = [[0] * n for _ in range(n)]
    for u, v in edges:
        g[u][v] = 1
        if not directed:
            g[v][u] = 1
    return g


def to_adjacency_list(n, edges, directed=False):
    g = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v)
        if not directed:
            g[v].append(u)
    return g


def degrees(n, edges, directed=False):
    """無向圖回傳每個點的度數；有向圖回傳 (入度, 出度)。"""
    if not directed:
        deg = [0] * n
        for u, v in edges:
            deg[u] += 1
            deg[v] += 1
        return deg
    indeg, outdeg = [0] * n, [0] * n
    for u, v in edges:
        outdeg[u] += 1
        indeg[v] += 1
    return indeg, outdeg
```

C++ 版本（鄰接表）：

```cpp
vector<vector<int>> buildGraph(int n, const vector<pair<int, int>>& edges, bool directed = false) {
    vector<vector<int>> g(n);
    for (auto [u, v] : edges) {
        g[u].push_back(v);
        if (!directed) g[v].push_back(u);
    }
    return g;
}
```

## 2. 走訪

**BFS**（廣度優先）：逐層往外，用佇列。在無權圖上，第一次走到某個點時的層數就是最短距離。

**DFS**（深度優先）：沿單一路徑深入再回頭，用遞迴或堆疊。適合找連通分量、找環、列舉路徑。

```python
from collections import deque


def bfs_order(g, start):
    seen = {start}
    order, q = [], deque([start])
    while q:
        u = q.popleft()
        order.append(u)
        for v in g[u]:
            if v not in seen:
                seen.add(v)                  # 放進佇列時就標記
                q.append(v)
    return order


def dfs_order(g, start):
    seen, order = set(), []

    def go(u):
        seen.add(u)
        order.append(u)
        for v in g[u]:
            if v not in seen:
                go(v)
    go(start)
    return order
```

### 例題 1：[1971. Find if Path Exists in Graph](https://leetcode.com/problems/find-if-path-exists-in-graph/)

無向圖中，`source` 能不能走到 `destination`？

```python
def valid_path(n, edges, source, destination):
    g = to_adjacency_list(n, edges)
    return destination in set(bfs_order(g, source))
```

### 例題 2：[1557. Minimum Number of Vertices to Reach All Nodes](https://leetcode.com/problems/minimum-number-of-vertices-to-reach-all-nodes/)

有向無環圖中，最少要從哪些點出發，才能走到所有點？**入度為 0 的點**必須選（沒有別人能走到它），而且它們就夠了（DAG 裡任何點往回追，最後都會追到入度為 0 的點）。

```python
def find_smallest_set_of_vertices(n, edges):
    indeg, _ = degrees(n, edges, directed=True)
    return [v for v in range(n) if indeg[v] == 0]
```

## 3. 後續主題

| 問題 | 演算法 |
|---|---|
| 最少步數（無權） | BFS |
| 最短路徑（有權） | Dijkstra、Bellman-Ford、Floyd |
| 有先後順序的排程 | 拓撲排序 |
| 動態合併、問是否連通 | 並查集 |
| 用最小成本連通所有點 | 最小生成樹 |
| 能互相走到的點 | 強連通分量 |

完整的地圖在[圖論總覽](/articles/08/00_introduction)。

## 4. 常見錯誤

1. **無向圖只加一個方向的邊**。
2. **BFS 取出時才標記走過**：同一個點被重複放進佇列。
3. **節點編號從 1 開始卻只開 n 格**。
4. **點許多還用鄰接矩陣**：`V = 10⁵` 時矩陣有 10¹⁰ 格。

## 練習

- [1971](https://leetcode.com/problems/find-if-path-exists-in-graph/)、[1557](https://leetcode.com/problems/minimum-number-of-vertices-to-reach-all-nodes/)（本篇例題）
- [997. Find the Town Judge](https://leetcode.com/problems/find-the-town-judge/)：入度與出度
- [841. Keys and Rooms](https://leetcode.com/problems/keys-and-rooms/)：能不能走到所有點

下一篇：[01-10 C++ 與 Python 容器對照](/articles/01/10_stl_containers)。
