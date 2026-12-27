---
title: 08-9. 橋與割點
order: 9
description: 以 dfn 與 low 在一次 DFS 內找出無向圖的橋與割點，並延伸至雙連通分量與最少補邊數
tags:
  - graph
  - Tarjan
  - 橋
  - 割點
  - 雙連通
date: '2026-12-06'
draft: false
---

# 橋與割點

網路可靠度分析需要判斷：移除某條邊或某個節點後，連通的無向圖是否仍然連通。對應兩個概念：

- **橋（bridge）**：移除這條邊，連通分量的數量會增加。
- **割點（articulation point / cut vertex）**：移除這個節點（和它所有的邊），連通分量的數量會增加。

這兩個問題都可以用[上一篇](/articles/08/08_scc_tarjan)的 `dfn` 與 `low`，在一次 DFS 內求得，時間為 **O(V + E)**。

## 1. DFS 樹的性質

無向圖做 DFS，邊分成兩種：

- **樹邊**：DFS 實際走過去的邊，形成一棵 DFS 樹。
- **回邊**：連到「祖先」的非樹邊。（無向圖的 DFS 不會出現橫跨不同子樹的邊，這是和有向圖最大的不同。）

於是，**子樹要連回外面，只有「回邊」這條路**。

定義和上一篇一樣：

- `dfn[u]`：`u` 第幾個被走到。
- `low[u]`：從 `u` 的子樹出發，最多用一條回邊，能碰到的最小 `dfn`。

## 2. 橋的判斷

對於樹邊 `u → v`（`u` 是父、`v` 是子）：

> 如果 `low[v] > dfn[u]`，那麼 `u—v` 是橋。

意思是：`v` 的整棵子樹，最多只能連回 `v` 自己或更晚的節點，**到不了 `u` 或 `u` 的祖先**，所以 `u—v` 是子樹和外界唯一的連線。

## 3. 割點的判斷

對於節點 `u`：

- **`u` 不是根**：如果它有某個子節點 `v` 滿足 `low[v] >= dfn[u]`，`u` 是割點。（`v` 的子樹連不到 `u` 的**上面**，移除 `u` 之後，這棵子樹就被孤立了。注意是 `>=`：連回 `u` 本身不算，因為 `u` 被移除了。）
- **`u` 是根**：如果它在 DFS 樹裡有**至少兩個子節點**，是割點。（根的不同子樹之間沒有回邊，移除根就斷開了。）

比較兩個判斷：橋是 `low[v] > dfn[u]`，割點是 `low[v] >= dfn[u]`，差在「是否回到 `u` 本身」。

下面的演示會一步一步算出每個節點的 `dfn/low`，並在回到父節點時判斷這條樹邊是不是橋，最後標出割點：

<graph-viz data-id="bridges"></graph-viz>

## 4. 實作

要注意兩件事：

1. 走到父節點的那條邊不能算回邊。為了處理**重邊**（兩個點之間有不只一條邊，只要有兩條平行邊，它們就都不是橋），以「邊的編號」排除剛走來的那條邊，而不是排除父節點。
2. 圖可能不連通，每個沒走過的點都要當起點跑一次。

```python
import sys


def bridge_ids(n, edges):
    """回傳橋在 edges 裡的編號。"""
    graph = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        graph[u].append((v, i))
        graph[v].append((u, i))

    dfn = [0] * n
    low = [0] * n
    timer = 0
    bridges = []
    sys.setrecursionlimit(max(1000, n * 2 + 100))

    def dfs(u, via):
        nonlocal timer
        timer += 1
        dfn[u] = low[u] = timer
        for v, i in graph[u]:
            if i == via:
                continue                       # 剛走來的那條邊不算回邊
            if dfn[v] == 0:
                dfs(v, i)
                low[u] = min(low[u], low[v])
                if low[v] > dfn[u]:
                    bridges.append(i)
            else:
                low[u] = min(low[u], dfn[v])   # 回邊

    for s in range(n):
        if dfn[s] == 0:
            dfs(s, -1)
    return bridges


def find_bridges(n, edges):
    """回傳橋的列表，每個橋是 edges 裡的 (u, v)，維持輸入時的寫法。"""
    return [edges[i] for i in bridge_ids(n, edges)]


def find_articulation_points(n, edges):
    """回傳割點的編號（由小到大）。"""
    graph = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        graph[u].append((v, i))
        graph[v].append((u, i))

    dfn = [0] * n
    low = [0] * n
    timer = 0
    is_cut = [False] * n
    sys.setrecursionlimit(max(1000, n * 2 + 100))

    def dfs(u, via, is_root):
        nonlocal timer
        timer += 1
        dfn[u] = low[u] = timer
        children = 0
        for v, i in graph[u]:
            if i == via:
                continue
            if dfn[v] == 0:
                children += 1
                dfs(v, i, False)
                low[u] = min(low[u], low[v])
                if not is_root and low[v] >= dfn[u]:
                    is_cut[u] = True
            else:
                low[u] = min(low[u], dfn[v])
        if is_root and children >= 2:
            is_cut[u] = True

    for s in range(n):
        if dfn[s] == 0:
            dfs(s, -1, True)
    return [u for u in range(n) if is_cut[u]]
```

C++ 版本（橋）：

```cpp
struct Bridges {
    int timer = 0;
    vector<vector<pair<int, int>>> g;       // (鄰居, 邊編號)
    vector<int> dfn, low;
    vector<int> bridgeIds;
    Bridges(int n, const vector<pair<int, int>>& edges) : g(n), dfn(n, 0), low(n, 0) {
        for (int i = 0; i < (int)edges.size(); i++) {
            g[edges[i].first].push_back({edges[i].second, i});
            g[edges[i].second].push_back({edges[i].first, i});
        }
        for (int s = 0; s < n; s++)
            if (!dfn[s]) dfs(s, -1);
    }
    void dfs(int u, int via) {
        dfn[u] = low[u] = ++timer;
        for (auto [v, i] : g[u]) {
            if (i == via) continue;
            if (!dfn[v]) {
                dfs(v, i);
                low[u] = min(low[u], low[v]);
                if (low[v] > dfn[u]) bridgeIds.push_back(i);
            } else {
                low[u] = min(low[u], dfn[v]);
            }
        }
    }
};
```

## 5. 例題

### 例題 1：[1192. Critical Connections in a Network](https://leetcode.com/problems/critical-connections-in-a-network/)

`n` 台伺服器，`connections` 是無向的連線，整個網路是連通的。**關鍵連線**是移除之後，有些伺服器就連不上彼此的連線。回傳所有關鍵連線（順序不限）。這就是「找橋」。

```python
def critical_connections(n, connections):
    return find_bridges(n, [tuple(c) for c in connections])
```

### 例題 2：最少補幾條邊，讓整張圖沒有橋

給一張連通的無向圖，最少要新增幾條邊，才能讓圖中**沒有任何橋**（任何一條邊壞掉，圖仍然連通）？

想法：把每個「不含橋」的部分縮成一個點（叫做**邊雙連通分量**），所有橋把這些點連成一棵樹。**樹的葉節點**（度數為 1 的點）必須補邊，因為葉節點只靠一座橋連到外面。每補一條邊最多可以讓兩個葉節點都不再是葉節點，所以答案是 `⌈葉節點數 / 2⌉`；如果整張圖本來就沒有橋，答案是 0。

```python
def min_edges_to_remove_bridges(n, edges):
    bridges = set(bridge_ids(n, edges))
    if not bridges:
        return 0

    # 去掉橋之後的連通分量就是邊雙連通分量（用並查集合併）
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, (u, v) in enumerate(edges):
        if i not in bridges:
            parent[find(u)] = find(v)

    degree = {}                              # 縮點後的樹，每個點被幾座橋連著
    for i in bridges:
        a, b = find(edges[i][0]), find(edges[i][1])
        degree[a] = degree.get(a, 0) + 1
        degree[b] = degree.get(b, 0) + 1
    leaves = sum(1 for d in degree.values() if d == 1)
    return (leaves + 1) // 2
```

這題的前提是「原圖連通」。如果不連通，要先連成一個整體，答案的算法不同。

## 6. 橋、割點與 SCC 的比較

| | 圖 | 找什麼 | 判斷 |
|---|---|---|---|
| SCC | 有向圖 | 能互相走到的點集合 | `low[u] == dfn[u]` 時彈出堆疊 |
| 橋 | 無向圖 | 移除會斷開的邊 | 樹邊 `u→v` 且 `low[v] > dfn[u]` |
| 割點 | 無向圖 | 移除會斷開的點 | 非根：`low[v] >= dfn[u]`；根：子節點 ≥ 2 |

三者都是同一個 DFS 時間戳的想法，只是「如何更新 `low`」和「如何判斷」略有不同。

## 7. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 橋、割點 | O(V + E) | O(V + E) |

## 8. 常見錯誤

1. **用父節點排除剛走來的邊**：遇到重邊會把兩條平行邊都當成同一條，橋會誤判。要用**邊編號**。
2. **橋和割點的比較符號混用**：橋是 `>`，割點是 `>=`。
3. **割點忘了單獨處理根節點**：根不適用 `low[v] >= dfn[u]`（那會讓根永遠被當割點），要用「子樹數 ≥ 2」。
4. **只從節點 0 開始 DFS**：圖不連通時，其他分量會漏掉。
5. **有向圖套用這套規則**：有向圖沒有「回邊只連祖先」的性質，要用 [SCC](/articles/08/08_scc_tarjan)。

## 練習

- [1192. Critical Connections in a Network](https://leetcode.com/problems/critical-connections-in-a-network/)（本篇例題）
- [1568. Minimum Number of Days to Disconnect Island](https://leetcode.com/problems/minimum-number-of-days-to-disconnect-island/)：答案只可能是 0、1、2，判斷是否為 1 會用到割點的概念

下一篇：[08-10 最小生成樹](/articles/08/10_mst)，用最少成本把所有點連起來。
