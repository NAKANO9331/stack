---
title: 08-6. Floyd-Warshall 演算法
order: 6
description: 以動態規劃求所有點對的最短距離；說明迴圈順序的必要性，並延伸至路徑還原、傳遞閉包與負環偵測
tags:
  - graph
  - Floyd-Warshall
  - 最短路徑
  - 動態規劃
  - 傳遞閉包
date: '2026-12-06'
draft: false
---

# Floyd-Warshall 演算法

[Dijkstra](/articles/08/04_dijkstra) 和 [Bellman-Ford](/articles/08/05_bellman_ford) 皆為單源演算法。若需要**所有點對**的最短距離，且節點數不大（約 400 以內），可使用 **Floyd-Warshall**。

此演算法為動態規劃，核心為三層迴圈。

## 1. 狀態定義

用鄰接矩陣 `dist[i][j]` 存「`i` 到 `j` 目前已知的最短距離」，一開始：

- `dist[i][i] = 0`
- `i → j` 有邊就是邊的權重（有重複邊取最小），沒有邊就是 ∞

接著依序考慮「**中繼點**」`k = 0, 1, …, n − 1`。定義：

> 處理完 `k` 之後，`dist[i][j]` 是「中間只經過編號 `0 … k` 的點」時，`i` 到 `j` 的最短距離。

加入新的中繼點 `k` 時，`i` 到 `j` 的最短路徑只有兩種可能：

- 不經過 `k`：還是原來的 `dist[i][j]`。
- 經過 `k`：必定是「`i` 先到 `k`，再從 `k` 到 `j`」，兩段都只用到編號更小的中繼點，也就是 `dist[i][k] + dist[k][j]`。

取兩者較小的，就是轉移式：

```
dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
```

<graph-viz data-id="floyd"></graph-viz>

## 2. 實作

```python
def floyd_warshall(n, edges, directed=True):
    """edges 是 (u, v, w)。回傳 n×n 的距離矩陣，走不到的是 inf。"""
    INF = float('inf')
    dist = [[INF] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for u, v, w in edges:
        dist[u][v] = min(dist[u][v], w)
        if not directed:
            dist[v][u] = min(dist[v][u], w)

    for k in range(n):                       # 中繼點一定要放在最外層
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    return dist
```

時間 **O(V³)**，空間 **O(V²)**。

C++ 版本：

```cpp
vector<vector<long long>> floydWarshall(int n, const vector<array<int, 3>>& edges, bool directed = true) {
    const long long INF = LLONG_MAX / 4;
    vector<vector<long long>> dist(n, vector<long long>(n, INF));
    for (int i = 0; i < n; i++) dist[i][i] = 0;
    for (auto& [u, v, w] : edges) {
        dist[u][v] = min<long long>(dist[u][v], w);
        if (!directed) dist[v][u] = min<long long>(dist[v][u], w);
    }
    for (int k = 0; k < n; k++)
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                if (dist[i][k] + dist[k][j] < dist[i][j])
                    dist[i][j] = dist[i][k] + dist[k][j];
    return dist;
}
```

### `k` 必須位於最外層的理由

轉移式依賴「只用 `0 … k − 1` 當中繼點」的結果。`k` 在最外層時，進入第 `k` 輪時整個矩陣都恰好是「中繼點限於 `0 … k − 1`」的狀態，轉移才成立。如果把 `k` 放到最內層，`dist[i][k]` 和 `dist[k][j]` 還沒有被更小的中繼點更新完，就可能漏掉路線。這是 Floyd 最常見的寫錯方式。

### 原地更新的正確性

沒有負環時，第 `k` 輪裡 `dist[i][k]` 和 `dist[k][j]` 本身不會被這一輪改變（因為 `dist[k][k] = 0`，`dist[i][k] + dist[k][k]` 不會比 `dist[i][k]` 小），所以不需要另外複製一份矩陣。

## 3. 還原路徑

多記一個 `nxt[i][j]`：「從 `i` 走向 `j`，第一步該走到哪個節點」。當經過 `k` 讓距離變短時，從 `i` 到 `j` 的第一步就等於從 `i` 到 `k` 的第一步。

```python
def floyd_with_path(n, edges):
    INF = float('inf')
    dist = [[INF] * n for _ in range(n)]
    nxt = [[-1] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
        nxt[i][i] = i
    for u, v, w in edges:
        if w < dist[u][v]:
            dist[u][v] = w
            nxt[u][v] = v

    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
                    nxt[i][j] = nxt[i][k]
    return dist, nxt


def get_path(nxt, i, j):
    if nxt[i][j] == -1:
        return []
    path = [i]
    while i != j:
        i = nxt[i][j]
        path.append(i)
    return path
```

## 4. 負權重與負環

Floyd 可以處理負權重的邊，只要沒有負環。有負環時，某個節點到自己的距離會變成負數，所以**跑完之後檢查 `dist[i][i] < 0`**，就知道有沒有（經過 `i` 的）負環。有負環時，矩陣裡的其他數字不能信。

## 5. 傳遞閉包

如果只想知道「`i` 能不能走到 `j`」，把距離換成布林，`min` 和加法換成 `or` 和 `and`：

```python
def transitive_closure(n, edges):
    reach = [[i == j for j in range(n)] for i in range(n)]
    for u, v in edges:
        reach[u][v] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]:
                        reach[i][j] = True
    return reach
```

## 6. 例題

### 例題 1：[1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance](https://leetcode.com/problems/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance/)

`n` 個城市，`edges` 是無向帶權的道路。對每個城市，算出「最短距離不超過 `distanceThreshold` 的**其他**城市」有幾個。回傳**數量最少**的城市；數量一樣少時回傳**編號最大**的。

「任兩點的最短距離」正是 Floyd，`n ≤ 100`，`O(n³)` 綽綽有餘。

```python
def find_the_city(n, edges, distance_threshold):
    dist = floyd_warshall(n, edges, directed=False)
    best_city, best_count = -1, n + 1
    for i in range(n):
        count = sum(1 for j in range(n) if j != i and dist[i][j] <= distance_threshold)
        if count <= best_count:            # 用 <=，數量相同時編號大的會覆蓋
            best_city, best_count = i, count
    return best_city
```

### 例題 2：[1462. Course Schedule IV](https://leetcode.com/problems/course-schedule-iv/)

有 `numCourses` 門課，`prerequisites` 裡的 `[a, b]` 表示「`a` 是 `b` 的先修課」（先修關係可以**間接**傳遞：`a` 是 `b` 的先修、`b` 是 `c` 的先修，那 `a` 也是 `c` 的先修）。多筆查詢 `queries` 的 `[u, v]` 問「`u` 是不是 `v` 的先修課」。

這就是傳遞閉包：先算好 `reach`，每筆查詢直接查表。

```python
def check_if_prerequisite(num_courses, prerequisites, queries):
    reach = transitive_closure(num_courses, prerequisites)
    return [reach[u][v] for u, v in queries]
```

`reach[i][i]` 一開始設成 `True`（自己能走到自己）。這題保證查詢的 `u` 和 `v` 不同，所以對角線不會影響答案；如果有其他題目會問「自己到自己」，要依題意決定這格該不該算。

## 7. 適用時機

- 節點數很少（約 400 以內）、而且要問**許多組**起點終點 → Floyd。
- 起點很少 → 對每個起點跑一次 [Dijkstra](/articles/08/04_dijkstra)（或 Bellman-Ford）通常更快。
- 想要程式碼最短、最不容易寫錯 → Floyd。
- 動態加邊、限制步數等進階需求 → 看[最短路徑如何選擇](/articles/08/07_shortest_path_choice)。

## 8. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 所有點對最短距離 | O(V³) | O(V²) |
| 路徑還原（單一路徑） | O(V) | O(V²) |
| 傳遞閉包 | O(V³) | O(V²) |

## 9. 常見錯誤

1. **`k` 不是最外層**：結果不完整，是最常見的錯誤。
2. **`INF` 設太小或太大**：`INF + INF` 在整數語言可能溢位；C++ 用 `LLONG_MAX / 4`，或在加法前先判斷兩段都不是 `INF`。
3. **忘了 `dist[i][i] = 0`**：自己到自己會被當成 ∞。
4. **重複邊直接覆蓋**：要取較小的權重。
5. **無向圖只填一個方向**：兩個方向都要填。
6. **有負環還相信矩陣**：先檢查 `dist[i][i] < 0`。

## 練習

- [1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance](https://leetcode.com/problems/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance/)、[1462. Course Schedule IV](https://leetcode.com/problems/course-schedule-iv/)（本篇例題）
- [399. Evaluate Division](https://leetcode.com/problems/evaluate-division/)：用 Floyd 的想法做「乘法」版本
- [2976. Minimum Cost to Convert String I](https://leetcode.com/problems/minimum-cost-to-convert-string-i/)：26 個字母之間的轉換成本，Floyd 的好題
- 技巧課程：[Floyd](/patterns/floyd)

下一篇：[08-7 最短路徑演算法的選擇](/articles/08/07_shortest_path_choice)，把前三種方法放在一起比較，再補上 0-1 BFS 與 DAG 最短路徑。
