---
title: 08-12. 最大流與最小割
order: 12
description: 以殘量圖與反向邊說明增廣路徑，實作 Edmonds-Karp 與 Dinic，並將匹配與不相交路徑轉換為最大流問題
tags:
  - graph
  - 最大流
  - 最小割
  - Dinic
  - Edmonds-Karp
date: '2026-12-06'
draft: false
---

# 最大流與最小割

流量網路是一個有向圖，每條邊具有**容量**，流量由**源點 `s`** 送往**匯點 `t`**。**最大流**問題求 `s` 到 `t` 的最大總流量。

流量必須滿足：

1. **容量限制**：每條邊上的流量不超過容量，也不為負。
2. **守恆**：除了 `s` 和 `t`，每個節點流進來的總量等於流出去的總量。

## 1. 演算法原理：增廣路徑

最樸素的做法：找一條 `s` 到 `t` 的路徑，路上每條邊都還有剩餘容量，就沿著路徑把「最窄的那一段」的流量推過去，重複到找不到路徑為止。

但這樣會有問題：**早先推的路徑可能擋住了更好的方案**，貪心地走並不保證最大。解法是引入**反向邊**：

> 每條邊 `u → v`（容量 `c`）旁邊，都放一條 `v → u`（初始容量 0）的**反向邊**。往 `u → v` 推了 `f` 的流量，就讓 `u → v` 的剩餘容量減 `f`、反向邊的剩餘容量加 `f`。

反向邊的意思是「**反悔**」：之後如果有路徑經過 `v → u`，等於把剛才送過去的流量**撤回** `f`，改道送去別的地方。

「由所有邊（含反向邊）的**剩餘容量**組成的圖」叫**殘量圖**。演算法變成：

> 在殘量圖上找 `s` 到 `t` 的路徑（**增廣路徑**），沿路徑推流（修改剩餘容量），直到殘量圖上 `s` 走不到 `t`。

**Ford-Fulkerson 定理**：殘量圖上沒有增廣路徑時，目前的流就是最大流。

<graph-viz data-id="max-flow"></graph-viz>

## 2. Edmonds-Karp 演算法

如何找增廣路徑會影響速度。Edmonds-Karp 規定用 **BFS**（最少邊數的路徑），時間 **O(V · E²)**，和容量數值大小無關。

存圖的方式是「**成對的邊**」：第 `i` 條邊和它的反向邊放在陣列的位置 `i` 和 `i ^ 1`，這樣找反向邊只要做 `^ 1`。

```python
from collections import deque


class MaxFlow:
    def __init__(self, n):
        self.n = n
        self.graph = [[] for _ in range(n)]   # graph[u]：從 u 出發的邊編號
        self.to = []                          # to[i]：第 i 條邊的終點
        self.cap = []                         # cap[i]：第 i 條邊的剩餘容量

    def add_edge(self, u, v, c):
        """加入 u→v（容量 c）和反向邊 v→u（容量 0），兩條邊編號相鄰。"""
        self.graph[u].append(len(self.to))
        self.to.append(v)
        self.cap.append(c)
        self.graph[v].append(len(self.to))
        self.to.append(u)
        self.cap.append(0)

    def edmonds_karp(self, s, t):
        flow = 0
        while True:
            prev_edge = [-1] * self.n           # 每個點是從哪條邊走到的
            prev_edge[s] = -2
            queue = deque([s])
            while queue and prev_edge[t] == -1:
                u = queue.popleft()
                for i in self.graph[u]:
                    if self.cap[i] > 0 and prev_edge[self.to[i]] == -1:
                        prev_edge[self.to[i]] = i
                        queue.append(self.to[i])
            if prev_edge[t] == -1:
                return flow                     # 殘量圖上 s 到不了 t
            # 路徑上最窄的剩餘容量
            push = float('inf')
            v = t
            while v != s:
                i = prev_edge[v]
                push = min(push, self.cap[i])
                v = self.to[i ^ 1]
            # 沿著路徑推流：正向減少、反向增加
            v = t
            while v != s:
                i = prev_edge[v]
                self.cap[i] -= push
                self.cap[i ^ 1] += push
                v = self.to[i ^ 1]
            flow += push
```

## 3. Dinic 演算法

Edmonds-Karp 每次 BFS 只推一條路徑，比較浪費。**Dinic** 的做法是：

1. 用 BFS 算出每個點離 `s` 的**層數**（只看還有剩餘容量的邊），建出「分層圖」。
2. 在分層圖上，只允許從第 `d` 層走到第 `d + 1` 層，用 DFS 盡可能推流，一次推出一整批（**阻塞流**）。DFS 用「當前弧」最佳化：每個點記住自己已嘗試到第幾條邊，已無法推流的邊不重複試。
3. 重複 1、2，直到 BFS 到不了 `t`。

時間複雜度最壞 **O(V² · E)**，但實務上非常快，是競賽與面試中最常用的模板。

```python
import sys


class Dinic(MaxFlow):
    def max_flow(self, s, t):
        sys.setrecursionlimit(max(1000, self.n * 2 + 100))
        flow = 0
        while True:
            level = [-1] * self.n
            level[s] = 0
            queue = deque([s])
            while queue:
                u = queue.popleft()
                for i in self.graph[u]:
                    if self.cap[i] > 0 and level[self.to[i]] == -1:
                        level[self.to[i]] = level[u] + 1
                        queue.append(self.to[i])
            if level[t] == -1:
                return flow

            ptr = [0] * self.n                  # 當前弧：每個點下一條要試的邊

            def dfs(u, limit):
                if u == t:
                    return limit
                while ptr[u] < len(self.graph[u]):
                    i = self.graph[u][ptr[u]]
                    v = self.to[i]
                    if self.cap[i] > 0 and level[v] == level[u] + 1:
                        got = dfs(v, min(limit, self.cap[i]))
                        if got > 0:
                            self.cap[i] -= got
                            self.cap[i ^ 1] += got
                            return got
                    ptr[u] += 1                 # 這條邊走不通，下次不用再試
                return 0

            while True:
                pushed = dfs(s, float('inf'))
                if pushed == 0:
                    break
                flow += pushed
```

C++ 版本：

```cpp
struct Dinic {
    struct Edge { int to; long long cap; };
    vector<Edge> edges;
    vector<vector<int>> g;
    vector<int> level, ptr;
    Dinic(int n) : g(n), level(n), ptr(n) {}
    void addEdge(int u, int v, long long c) {
        g[u].push_back(edges.size());
        edges.push_back({v, c});
        g[v].push_back(edges.size());
        edges.push_back({u, 0});
    }
    bool bfs(int s, int t) {
        fill(level.begin(), level.end(), -1);
        level[s] = 0;
        queue<int> q;
        q.push(s);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (int i : g[u])
                if (edges[i].cap > 0 && level[edges[i].to] == -1) {
                    level[edges[i].to] = level[u] + 1;
                    q.push(edges[i].to);
                }
        }
        return level[t] != -1;
    }
    long long dfs(int u, int t, long long limit) {
        if (u == t) return limit;
        for (int& k = ptr[u]; k < (int)g[u].size(); k++) {
            int i = g[u][k];
            int v = edges[i].to;
            if (edges[i].cap > 0 && level[v] == level[u] + 1) {
                long long got = dfs(v, t, min(limit, edges[i].cap));
                if (got > 0) {
                    edges[i].cap -= got;
                    edges[i ^ 1].cap += got;
                    return got;
                }
            }
        }
        return 0;
    }
    long long maxFlow(int s, int t) {
        long long flow = 0;
        while (bfs(s, t)) {
            fill(ptr.begin(), ptr.end(), 0);
            while (long long pushed = dfs(s, t, LLONG_MAX)) flow += pushed;
        }
        return flow;
    }
};
```

## 4. 最小割

**割**是把節點分成兩個集合 `S` 和 `T`，`s ∈ S`、`t ∈ T`。割的**容量**是從 `S` 指向 `T` 的所有邊的容量總和。直覺：把這些邊切斷，`s` 就再也到不了 `t`。

> **最大流最小割定理**：最大流的值，等於所有割中容量最小的那一個。

要找出一個最小割：最大流算完之後，在殘量圖上從 `s` 做 BFS，能走到的點就是 `S`，其餘是 `T`。容量被用滿的、從 `S` 指向 `T` 的邊就是被切斷的那些。

```python
def min_cut_source_side(flow_net, s):
    """在 flow_net（已經算完最大流）的殘量圖上，回傳 s 還走得到的節點集合。"""
    seen = {s}
    queue = deque([s])
    while queue:
        u = queue.popleft()
        for i in flow_net.graph[u]:
            v = flow_net.to[i]
            if flow_net.cap[i] > 0 and v not in seen:
                seen.add(v)
                queue.append(v)
    return seen
```

## 5. 問題轉換

### 二分圖最大匹配

建一個超級源點 `S` 連到每個左邊的點（容量 1），每個左邊的點連到它可以配的右邊的點（容量 1），每個右邊的點連到超級匯點 `T`（容量 1）。最大流的值就是[最大匹配](/articles/08/11_bipartite_matching)的大小。

```python
def matching_by_flow(n_left, n_right, adj):
    S, T = n_left + n_right, n_left + n_right + 1
    net = Dinic(n_left + n_right + 2)
    for u in range(n_left):
        net.add_edge(S, u, 1)
        for v in adj[u]:
            net.add_edge(u, n_left + v, 1)
    for v in range(n_right):
        net.add_edge(n_left + v, T, 1)
    return net.max_flow(S, T)
```

### 邊不相交路徑的最多條數

有向圖中，從 `s` 到 `t` 最多能找出幾條**彼此不共用邊**的路徑？每條邊容量設成 1，最大流就是答案（Menger 定理：它也等於「最少移除幾條邊，就讓 `s` 到不了 `t`」）。

```python
def max_edge_disjoint_paths(n, edges, s, t):
    net = Dinic(n)
    for u, v in edges:
        net.add_edge(u, v, 1)
    return net.max_flow(s, t)
```

### 其他常見的建模

- **點的容量限制**（每個點最多經過一次）：把點拆成「入點 → 出點」，中間連一條容量 1 的邊。
- **多個源點／匯點**：加一個超級源點連到所有源點、所有匯點連到超級匯點，容量設成無限大。
- **最少成本地切斷**：直接用最小割（例如圖像分割、專案選擇）。

## 6. 選擇準則

| 情況 | 用 |
|---|---|
| 容量不大、點很少、想快點寫完 | Edmonds-Karp |
| 一般的最大流題目、需要效率 | **Dinic**（預設選擇） |
| 純二分圖匹配 | [匈牙利演算法](/articles/08/11_bipartite_matching)就夠了，更短 |
| 有成本、要最小成本最大流 | 另外的演算法（最小費用流），本章不涵蓋 |

## 7. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| Edmonds-Karp | O(VE²) | O(V + E) |
| Dinic | O(V²E) | O(V + E) |
| Dinic（二分圖匹配） | O(E√V) | O(V + E) |

## 8. 常見錯誤

1. **忘了加反向邊**：最大流會算小，這是最致命的錯誤，而且小圖上有時看不出來。
2. **反向邊的初始容量不是 0**：無向邊要加兩條「正反各 `c`」的邊，不要和反向邊混為一談。
3. **推流時只減了正向、沒加反向**：反向邊不會獲得可以「反悔」的容量。
4. **Dinic 的 DFS 沒有當前弧最佳化**：結果仍然正確，但可能慢許多。
5. **多重邊、自環**：多重邊直接各自加；自環沒有作用，加進去也不影響結果。
6. **把最大流的路徑當成答案**：最大流只是「流量值」，要求具體路徑需要額外做流分解。

## 練習

- [LeetCode 1349. Maximum Students Taking Exam](https://leetcode.com/problems/maximum-students-taking-exam/)：最大獨立集轉成匹配，可以用最大流實作。
- 競賽類題庫（Luogu P3376、CSES Download Speed 等）有標準的模板題，適合用來測試自己的模板。

本章到這裡結束。回到[圖論總覽](/articles/08/00_introduction)，用那張「問題 → 演算法」地圖複習一次。
