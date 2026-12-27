---
title: 08-4. Dijkstra 演算法
order: 4
description: 求非負權重圖的單源最短路徑；以最小堆積每次確定一個距離最小的節點，並應用於網路延遲、最小體力與最短路徑計數
tags:
  - graph
  - Dijkstra
  - 最短路徑
  - 堆積
date: '2026-12-06'
draft: false
---

# Dijkstra 演算法

[BFS](/articles/08/01_dfs_bfs_cycle) 能算最少「邊數」，因為每條邊的成本都是 1。一旦邊有各自的權重（距離、時間、費用），「邊數最少」不等於「總成本最少」，需要新的方法。

**Dijkstra** 解決的問題是：給定一個起點，求它到**每個**節點的最小總成本，前提是**所有邊權重都 ≥ 0**。

## 1. 演算法原理

維護每個節點目前已知的最短距離 `dist[v]`（一開始起點是 0，其他是 ∞）。重複做這件事：

1. 在**還沒確定**的節點裡，挑 `dist` 最小的那個 `u`。
2. 宣布 `dist[u]` 就是最終答案。
3. **鬆弛**（relax）`u` 的每條出邊 `u → v, 權重 w`：如果 `dist[u] + w < dist[v]`，就更新 `dist[v]`。

<graph-viz data-id="dijkstra"></graph-viz>

**第 2 步成立的原因**：假設 `u` 是目前 `dist` 最小的未確定節點。任何從起點到 `u` 的其他路線，必須先經過某個「還沒確定」的節點 `x`，而 `dist[x] ≥ dist[u]`，之後的邊權重又都不是負的，所以那條路線的總成本不可能比 `dist[u]` 更小。因此 `dist[u]` 已經是最小。**只要有一條負權重的邊，這個論證就崩潰**，這就是 Dijkstra 不能處理負權重的原因（請改用 [Bellman-Ford](/articles/08/05_bellman_ford)）。

## 2. 以最小堆積實作

「挑 `dist` 最小的未確定節點」用最小堆積（Python 的 `heapq`）。堆積裡存 `(距離, 節點)`。

Python 的 `heapq` 沒有「降低某個元素的值」的操作，所以用**惰性刪除**：發現更短的距離就直接再放一筆新的進堆積，舊的留在裡面，取出時如果它的距離比 `dist` 記錄的還大，就是過期資料，直接略過。

```python
import heapq


def dijkstra(graph, start):
    """graph[u] 是 [(v, w), ...]，所有 w >= 0。回傳 dist，走不到的是 inf。"""
    INF = float('inf')
    dist = [INF] * len(graph)
    dist[start] = 0
    heap = [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                       # 過期的資料
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist
```

時間 **O((V + E) log V)**（堆積裡最多 E 筆資料，每筆 log 的成本）。

C++ 版本：

```cpp
vector<long long> dijkstra(const vector<vector<pair<int, int>>>& graph, int start) {
    const long long INF = LLONG_MAX / 4;
    vector<long long> dist(graph.size(), INF);
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
    dist[start] = 0;
    pq.push({0, start});
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;
        for (auto [v, w] : graph[u]) {
            if (d + w < dist[v]) {
                dist[v] = d + w;
                pq.push({dist[v], v});
            }
        }
    }
    return dist;
}
```

### 還原路徑

多記一個 `prev[v]`：每次更新 `dist[v]` 時，記下是從誰來的。最後從終點沿著 `prev` 往回走。

```python
def dijkstra_path(graph, start, target):
    INF = float('inf')
    dist = [INF] * len(graph)
    prev = [-1] * len(graph)
    dist[start] = 0
    heap = [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    if dist[target] == INF:
        return INF, []
    path = [target]
    while path[-1] != start:
        path.append(prev[path[-1]])
    return dist[target], path[::-1]
```

## 3. 例題

### 例題 1：[743. Network Delay Time](https://leetcode.com/problems/network-delay-time/)

`n` 個節點（編號 `1 … n`），`times` 裡的 `[u, v, w]` 表示訊號從 `u` 傳到 `v` 要 `w` 單位時間（有向）。從節點 `k` 發出訊號，要多久才能讓**所有**節點都收到？有人收不到就回傳 `-1`。

這就是「單源最短路徑，取最大值」：每個節點收到的時間是它的最短距離，全部收到的時間是這些距離的最大值。

```python
def network_delay_time(times, n, k):
    graph = [[] for _ in range(n + 1)]
    for u, v, w in times:
        graph[u].append((v, w))
    dist = dijkstra(graph, k)
    worst = max(dist[1:])
    return worst if worst != float('inf') else -1
```

### 例題 2：[1631. Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/)

`heights` 是一個高度網格，從左上走到右下，一條路徑的「體力」是**路徑上相鄰格子高度差的最大值**。求最小的體力。

成本不是「加總」而是「取最大」，但 Dijkstra 的核心（每次確定目前成本最小的點）照樣成立：只要「走更遠的路成本不會變小」。把鬆弛換成 `max(目前體力, 這一步的高度差)` 即可。

```python
def minimum_effort_path(heights):
    rows, cols = len(heights), len(heights[0])
    INF = float('inf')
    effort = [[INF] * cols for _ in range(rows)]
    effort[0][0] = 0
    heap = [(0, 0, 0)]
    while heap:
        e, r, c = heapq.heappop(heap)
        if e > effort[r][c]:
            continue
        if (r, c) == (rows - 1, cols - 1):
            return e
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                ne = max(e, abs(heights[nr][nc] - heights[r][c]))
                if ne < effort[nr][nc]:
                    effort[nr][nc] = ne
                    heapq.heappush(heap, (ne, nr, nc))
    return 0
```

### 例題 3：[1976. Number of Ways to Arrive at Destination](https://leetcode.com/problems/number-of-ways-to-arrive-at-destination/)

無向帶權圖，求從 `0` 走到 `n − 1` 的**最短路徑有幾條**，答案對 `10^9 + 7` 取餘數。

在 Dijkstra 裡多記一個 `ways[v]`：

- 找到**更短**的路到 `v`：`ways[v] = ways[u]`（之前的作廢）。
- 找到**一樣短**的路到 `v`：`ways[v] += ways[u]`。

因為 `u` 被確定時，所有能讓 `dist[u]` 變成最短的前一步都已經處理過了，所以 `ways[u]` 在 `u` 被取出時就是完整的。這需要權重都是**正數**（權重為 0 的邊會破壞這個順序）。

```python
def count_paths(n, roads):
    MOD = 10**9 + 7
    graph = [[] for _ in range(n)]
    for u, v, w in roads:
        graph[u].append((v, w))
        graph[v].append((u, w))

    INF = float('inf')
    dist = [INF] * n
    ways = [0] * n
    dist[0], ways[0] = 0, 1
    heap = [(0, 0)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                ways[v] = ways[u]
                heapq.heappush(heap, (nd, v))
            elif nd == dist[v]:
                ways[v] = (ways[v] + ways[u]) % MOD
    return ways[n - 1] % MOD
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 最小堆積實作 | O((V + E) log V) | O(V + E) |

## 5. 常見錯誤

1. **有負權重還用 Dijkstra**：結果可能錯，而且不會報錯。有負邊請看 [Bellman-Ford](/articles/08/05_bellman_ford)。
2. **忘了略過過期資料**：少了 `if d > dist[u]: continue`，結果仍然正確，但同一個節點會被展開許多次，最壞情況變慢。
3. **在堆積裡只放節點，不放距離**：堆積要按距離排序，所以元組的第一個元素必須是距離。
4. **無向圖只加了一個方向**：建圖時兩個方向都要加。
5. **用 `INF = 10**9` 這種「看起來夠大」的數**：加法之後可能溢位或比真實距離還小。Python 用 `float('inf')`，C++ 用 `LLONG_MAX / 4` 之類留空間的數。
6. **在堆積取出時才更新 `dist`**：要在放進堆積之前就更新，才能擋掉較差的重複資料。

## 練習

- [743. Network Delay Time](https://leetcode.com/problems/network-delay-time/)、[1631. Path With Minimum Effort](https://leetcode.com/problems/path-with-minimum-effort/)、[1976. Number of Ways to Arrive at Destination](https://leetcode.com/problems/number-of-ways-to-arrive-at-destination/)（本篇例題）
- [1514. Path with Maximum Probability](https://leetcode.com/problems/path-with-maximum-probability/)：機率相乘，改成最大堆積
- [787. Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/)：多了「最多 k 站」的限制，下一篇處理
- 技巧課程：[Dijkstra](/patterns/dijkstra)、[最短路徑主題](/patterns/topic/shortest-path)

下一篇：[08-5 Bellman-Ford 與 SPFA](/articles/08/05_bellman_ford)，處理負權重的情況。
