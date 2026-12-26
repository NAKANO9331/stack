---
title: 01-9. 圖：表示方法與基本走訪
order: 9
description: 圖是最一般的關係結構；比較鄰接矩陣、鄰接表、邊列表，從題目輸入建圖，計算度數、用 BFS 與 DFS 走訪，並認識圖論章會學到的演算法
tags:
  - 圖
  - 鄰接表
  - BFS
  - DFS
date: '2026-12-06'
draft: false
---

# 圖：表示方法與基本走訪

**圖** = 節點（vertex）＋邊（edge）。樹、鏈結串列都是圖的特例。社交網路、地圖、課程先修、網頁連結，都是圖。

- **有向／無向**：邊有沒有方向。
- **帶權／無權**：邊上有沒有數字（距離、成本）。
- **稀疏／稠密**：邊數遠小於或接近 `V²`。

圖論的完整內容在[第 8 章](/articles/08/00_introduction)；這一篇只講表示方法和最基本的走訪。

## 1. 三種表示方法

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

**BFS**（廣度優先）：一層一層往外，用佇列。在無權圖上，第一次走到某個點時的層數就是最短距離。

**DFS**（深度優先）：一路走到底再回頭，用遞迴或堆疊。適合找連通塊、找環、列舉路徑。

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

有向無環圖中，最少要從哪些點出發，才能走到所有點？**入度為 0 的點**一定要選（沒有別人能走到它），而且它們就夠了（DAG 裡任何點往回追，最後都會追到入度為 0 的點）。

```python
def find_smallest_set_of_vertices(n, edges):
    indeg, _ = degrees(n, edges, directed=True)
    return [v for v in range(n) if indeg[v] == 0]
```

## 3. 圖論章會學到的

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
4. **點很多還用鄰接矩陣**：`V = 10⁵` 時矩陣有 10¹⁰ 格。

## 練習

- [1971](https://leetcode.com/problems/find-if-path-exists-in-graph/)、[1557](https://leetcode.com/problems/minimum-number-of-vertices-to-reach-all-nodes/)（本篇例題）
- [997. Find the Town Judge](https://leetcode.com/problems/find-the-town-judge/)：入度與出度
- [841. Keys and Rooms](https://leetcode.com/problems/keys-and-rooms/)：能不能走到所有點

下一篇：[01-10 C++ 容器與 Python 對照](/articles/01/10_stl_containers)。
