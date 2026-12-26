---
title: 08-10. 最小生成樹：Kruskal 與 Prim
order: 10
description: 用最少的總成本把所有點連起來；理解「切割性質」後，Kruskal 和 Prim 都是它的直接應用
tags:
  - graph
  - 最小生成樹
  - Kruskal
  - Prim
  - 並查集
date: '2026-12-06'
draft: false
---

# 最小生成樹：Kruskal 與 Prim

要在 `n` 個城市之間鋪光纖，每條可能的線路有不同的造價，目標是**所有城市彼此連通，總造價最小**。這就是**最小生成樹（MST，Minimum Spanning Tree）**問題。

- **生成樹**：連通 `n` 個點、**只用 `n − 1` 條邊**、沒有環的子圖。
- **最小生成樹**：所有生成樹裡，邊權重總和最小的那一棵。
- 只適用於**無向、連通**的帶權圖。如果圖不連通，每個連通塊各有一棵，合起來叫最小生成森林。
- 最小生成樹**不一定唯一**（權重相同的邊可以互換），但**總權重一定唯一**。

> 注意：MST 最小化的是「邊的總和」，**不保證**任兩點之間的路徑是最短的。要最短路徑請看 [Dijkstra](/articles/08/04_dijkstra)。

## 1. 為什麼貪心是對的：切割性質

把所有節點分成兩組（任意分法）。連接兩組的邊叫做這個切割的**橫跨邊**。

> **切割性質**：橫跨邊裡權重最小的那一條（如果有並列，任選其一），一定屬於某一棵最小生成樹。

白話證明：假設有一棵最小生成樹 `T` 不包含這條最輕的橫跨邊 `e`。把 `e` 加進 `T`，會形成一個環；這個環一定還會跨越切割再一次，經過另一條橫跨邊 `f`。`f` 的權重 ≥ `e`，把 `f` 換成 `e`，總權重不會變大，仍然是生成樹。所以存在一棵包含 `e` 的最小生成樹。

Kruskal 和 Prim 的差別，只是「選哪一個切割」。

## 2. Kruskal：從最輕的邊開始挑

1. 把所有邊依權重由小到大排序。
2. 依序檢查每條邊：如果它的兩端**還沒連通**，就選它；如果兩端已經連通，選它會成環，跳過。
3. 選滿 `n − 1` 條邊就結束。

「兩端是否連通」就是[並查集](/articles/08/02_union_find)最擅長的事：`union` 回傳 `False` 就表示成環。

<graph-viz data-id="kruskal"></graph-viz>

```python
class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.count = n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True


def kruskal(n, edges):
    """edges 是 (u, v, w)。回傳 (總權重, 選到的邊)；圖不連通時回傳 (None, [])。"""
    uf = UnionFind(n)
    total, chosen = 0, []
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        if uf.union(u, v):
            total += w
            chosen.append((u, v, w))
            if len(chosen) == n - 1:
                break
    if uf.count != 1:
        return None, []
    return total, chosen
```

時間 **O(E log E)**，主要是排序。

C++ 版本：

```cpp
// edges 的每個元素是 {u, v, w}
long long kruskal(int n, vector<array<int, 3>> edges) {
    sort(edges.begin(), edges.end(), [](auto& a, auto& b) { return a[2] < b[2]; });
    vector<int> parent(n);
    iota(parent.begin(), parent.end(), 0);
    function<int(int)> find = [&](int x) { return parent[x] == x ? x : parent[x] = find(parent[x]); };
    long long total = 0;
    int used = 0;
    for (auto& [u, v, w] : edges) {
        int a = find(u), b = find(v);
        if (a != b) {                                        // 兩端還沒連通，才選這條邊
            parent[a] = b;
            total += w;
            if (++used == n - 1) break;
        }
    }
    return used == n - 1 ? total : -1;                       // -1 表示不連通
}
```

## 3. Prim：從一個點長出一棵樹

1. 從任意一個點出發，它自己是「已經在樹裡」的集合。
2. 每一步：在「連接樹內和樹外」的所有邊中，挑**最輕**的那一條，把它的樹外端點加進樹。
3. 重複到所有點都在樹裡。

這是套用切割性質：切割就是「樹內 vs 樹外」。實作上用最小堆放「候選邊」，和 [Dijkstra](/articles/08/04_dijkstra) 長得很像，差別是堆裡比較的是**單條邊的權重**，不是從起點累積的距離。

<graph-viz data-id="prim"></graph-viz>

```python
import heapq


def prim(n, graph):
    """graph[u] 是 [(v, w), ...]（無向，兩個方向都要有）。回傳總權重；不連通回傳 None。"""
    in_tree = [False] * n
    heap = [(0, 0)]                      # (連到樹的邊權重, 節點)，從 0 號節點開始
    total = count = 0
    while heap and count < n:
        w, u = heapq.heappop(heap)
        if in_tree[u]:
            continue                     # 已經被更輕的邊連進來了
        in_tree[u] = True
        total += w
        count += 1
        for v, nw in graph[u]:
            if not in_tree[v]:
                heapq.heappush(heap, (nw, v))
    return total if count == n else None
```

時間 **O(E log V)**。

稠密圖（例如「平面上 `n` 個點，任兩點之間都有邊」）邊數接近 `n²`，不需要堆，直接用陣列維護每個點「距離樹的最短一條邊」，時間 **O(V²)**：

```python
def prim_dense(n, dist):
    """dist(i, j) 回傳 i、j 之間的邊權重。適合邊很多的完全圖。"""
    INF = float('inf')
    best = [INF] * n                     # best[v]：v 連到目前這棵樹的最小邊權重
    in_tree = [False] * n
    best[0] = 0
    total = 0
    for _ in range(n):
        u = -1
        for v in range(n):
            if not in_tree[v] and (u == -1 or best[v] < best[u]):
                u = v
        in_tree[u] = True
        total += best[u]
        for v in range(n):
            if not in_tree[v]:
                best[v] = min(best[v], dist(u, v))
    return total
```

## 4. 怎麼選

| | Kruskal | Prim（堆） | Prim（陣列） |
|---|---|---|---|
| 思路 | 全部邊由輕到重，不成環就選 | 從一個點長出去 | 同左，不用堆 |
| 時間 | O(E log E) | O(E log V) | O(V²) |
| 需要 | 邊列表 + 並查集 | 鄰接表 + 堆 | 能快速算任兩點的權重 |
| 適合 | 稀疏圖、邊已經在列表裡 | 稀疏圖 | **稠密圖、完全圖** |

## 5. 例題

### 例題 1：[1584. Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/)

平面上有 `n` 個點，兩點之間的成本是曼哈頓距離 `|x1 − x2| + |y1 − y2|`。求把所有點連通的最小總成本。

每兩個點之間都有邊，是完全圖，用 `prim_dense` 最合適：

```python
def min_cost_connect_points(points):
    def dist(i, j):
        return abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1])
    return prim_dense(len(points), dist)
```

### 例題 2：[1135. Connecting Cities With Minimum Cost](https://leetcode.com/problems/connecting-cities-with-minimum-cost/)（會員題）

`n` 個城市（編號 `1 … n`），`connections` 裡的 `[a, b, cost]` 是可以鋪設的雙向線路及造價。求連通所有城市的最小總造價，做不到回傳 `-1`。這是 Kruskal 的直接應用（注意編號從 1 開始）。

```python
def minimum_cost(n, connections):
    edges = [(a - 1, b - 1, c) for a, b, c in connections]
    total, _ = kruskal(n, edges)
    return -1 if total is None else total
```

### 補充：MST 的兩個性質

- **環上最重的邊不會在 MST 裡**（如果它是環上唯一最重）。這是切割性質的反面，也是[1489. Find Critical and Pseudo-Critical Edges](https://leetcode.com/problems/find-critical-and-pseudo-critical-edges-in-minimum-spanning-tree/)的基礎。
- **最大生成樹**：把排序改成由大到小（Kruskal），或把堆改成最大堆（Prim），或把所有權重取負號。

## 6. 常見錯誤

1. **邊數少於 `n − 1` 或不連通卻直接回傳總和**：要檢查是不是真的連通了（`n − 1` 條邊、或並查集只剩一組）。
2. **Prim 的堆放了「從起點累積的距離」**：那是 Dijkstra。Prim 放的是**單條邊**的權重。
3. **無向圖建圖時只加一個方向**：Prim 需要兩個方向。
4. **節點編號從 1 開始，並查集只開 `n` 格**：要換成 0 開始，或開 `n + 1`。
5. **把 MST 當成最短路徑樹**：兩者通常不同。

## 練習

- [1584. Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/)、[1135. Connecting Cities With Minimum Cost](https://leetcode.com/problems/connecting-cities-with-minimum-cost/)（本篇例題）
- [1319. Number of Operations to Make Network Connected](https://leetcode.com/problems/number-of-operations-to-make-network-connected/)：沒有權重的連通問題
- [1489. Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree](https://leetcode.com/problems/find-critical-and-pseudo-critical-edges-in-minimum-spanning-tree/)：進階

下一篇：[08-11 二分圖與匹配](/articles/08/11_bipartite_matching)，把點分成兩邊，問能不能分、能配對幾組。
