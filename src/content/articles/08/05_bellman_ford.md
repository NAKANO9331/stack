---
title: 08-5. Bellman-Ford 與 SPFA
order: 5
description: 反覆鬆弛所有邊，以處理負權重、偵測負環，並求邊數受限的最短路徑
tags:
  - graph
  - Bellman-Ford
  - SPFA
  - 負權重
  - 負環
date: '2026-12-06'
draft: false
---

# Bellman-Ford 與 SPFA

[Dijkstra](/articles/08/04_dijkstra) 的前提是權重不為負。當成本可能為負（例如折扣、退款，或取對數後的匯率），或**路徑的邊數受到限制**時，應使用 Bellman-Ford。

## 1. 演算法原理：逐輪鬆弛所有邊

先定義**鬆弛**：對一條邊 `u → v`，權重 `w`，如果 `dist[u] + w < dist[v]`，就把 `dist[v]` 更新成 `dist[u] + w`。

Bellman-Ford 的做法很樸素：**把所有邊都鬆弛一遍，重複 `V − 1` 輪。**

為什麼 `V − 1` 輪夠？一條最短路徑如果沒有環，最多經過 `V − 1` 條邊。可以用歸納法看：

- 第 0 輪之前，`dist[起點] = 0` 是正確的。
- 一條最短路徑的第 `i` 條邊，在第 `i` 輪之前它的起點 `dist` 已經正確，所以第 `i` 輪鬆弛這條邊後，終點的 `dist` 也正確。

所以「**跑了 k 輪之後，`dist[v]` 不會比『最多用 k 條邊走到 v』的最短距離更差**」，`V − 1` 輪就涵蓋了所有簡單路徑。

<graph-viz data-id="bellman-ford"></graph-viz>

```python
def bellman_ford(n, edges, start):
    """edges 是 (u, v, w)。回傳 (dist, 有沒有從起點可達的負環)。"""
    INF = float('inf')
    dist = [INF] * n
    dist[start] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break                          # 這輪沒有任何更新，之後也不會有
    # 第 n 輪：還能更新就代表有負環
    has_negative_cycle = any(
        dist[u] != INF and dist[u] + w < dist[v] for u, v, w in edges
    )
    return dist, has_negative_cycle
```

時間 **O(V · E)**。

C++ 版本：

```cpp
bool bellmanFord(int n, const vector<array<int, 3>>& edges, int start, vector<long long>& dist) {
    const long long INF = LLONG_MAX / 4;
    dist.assign(n, INF);
    dist[start] = 0;
    for (int i = 0; i < n - 1; i++) {
        bool changed = false;
        for (auto& [u, v, w] : edges) {
            if (dist[u] != INF && dist[u] + w < dist[v]) {
                dist[v] = dist[u] + w;
                changed = true;
            }
        }
        if (!changed) break;
    }
    for (auto& [u, v, w] : edges)
        if (dist[u] != INF && dist[u] + w < dist[v]) return false;   // 有負環
    return true;
}
```

## 2. 負環

**負環**是總權重為負的環。繞著它走一圈，總成本就更低，可以一直繞下去，最短距離變成 −∞，「最短路徑」沒有意義。

偵測方法就是上面的第 `V` 輪：如果最短路徑都已經在 `V − 1` 輪內收斂，第 `V` 輪不應該再有更新；還有更新，就代表某條路徑一直在變短，只可能是負環。要注意這只偵測「**從起點能走到的**」負環，走不到的負環不影響答案。

無向圖的一條負權重邊本身就是負環（來回走一次就變小），所以**有負權重的題目幾乎都是有向圖**。

## 3. 限制最多走 k 條邊

上面的結論「第 k 輪後等於最多用 k 條邊」只在每輪都**用上一輪的結果**來鬆弛時才嚴格成立。如果同一輪裡剛更新完的 `dist` 立刻又被拿去鬆弛下一條邊，這一輪就可能走了不只一條邊。所以要限制步數時，**每輪開始前先複製一份上一輪的 `dist`**，只從複製的那份讀取。

### 例題 1：[787. Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/)

`n` 個城市，`flights` 裡的 `[from, to, price]` 是單向航班。求從 `src` 到 `dst`、**中途最多轉機 `k` 次**的最低總票價，不可能就回傳 `-1`。轉機 `k` 次等於最多搭 `k + 1` 班飛機，也就是最多 `k + 1` 條邊，所以跑 `k + 1` 輪。

```python
def find_cheapest_price(n, flights, src, dst, k):
    INF = float('inf')
    dist = [INF] * n
    dist[src] = 0
    for _ in range(k + 1):
        prev = dist[:]                     # 這一輪只能用上一輪的結果
        for u, v, w in flights:
            if prev[u] != INF and prev[u] + w < dist[v]:
                dist[v] = prev[u] + w
    return dist[dst] if dist[dst] != INF else -1
```

這題不能直接用 Dijkstra，因為「便宜」的路線可能轉機次數太多而不能用；Dijkstra 只看成本、不記步數。

### 延伸：以負環偵測匯率套利

給一組匯率，問能不能從某個貨幣出發，經過一連串兌換之後賺錢回到自己（套利）。把匯率 `r` 換成邊權重 `−log(r)`：連乘大於 1，等價於連加小於 0，也就是**負環**。其關鍵為取對數將連乘轉換為連加，再取負號，使套利對應到負環（浮點數比較要留意誤差，本篇不附程式）。

## 4. SPFA：以佇列減少鬆弛次數

Bellman-Ford 每輪都掃過所有邊，但只有 `dist` 剛剛變小的節點，它的出邊才可能帶來新的更新。**SPFA**（Shortest Path Faster Algorithm）就利用這一點：用佇列記錄「`dist` 剛變小、還需要處理」的節點。

```python
from collections import deque


def spfa(n, edges, start):
    """回傳 (dist, 有沒有負環)。"""
    INF = float('inf')
    graph = [[] for _ in range(n)]
    for u, v, w in edges:
        graph[u].append((v, w))

    dist = [INF] * n
    dist[start] = 0
    in_queue = [False] * n
    count = [0] * n                        # 每個點入隊的次數
    queue = deque([start])
    in_queue[start] = True
    count[start] = 1
    while queue:
        u = queue.popleft()
        in_queue[u] = False
        for v, w in graph[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                if not in_queue[v]:
                    queue.append(v)
                    in_queue[v] = True
                    count[v] += 1
                    if count[v] > n:       # 一個點入隊超過 n 次 → 負環
                        return dist, True
    return dist, False
```

SPFA 在一般的圖上通常很快，但**最壞情況和 Bellman-Ford 一樣是 O(V · E)**，而且有人專門出得出會讓它退化的測資。所以：

- 沒有負權重 → 用 Dijkstra，不要用 SPFA。
- 有負權重、圖不大 → SPFA 或 Bellman-Ford 都可以。
- 限制步數 → 只能用 Bellman-Ford（每輪複製）。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| Bellman-Ford | O(VE) | O(V) |
| 負環偵測 | O(VE) | O(V) |
| 最多 k 條邊 | O(kE) | O(V) |
| SPFA | 最壞 O(VE) | O(V) |

## 6. 常見錯誤

1. **把負權重的圖交給 Dijkstra**：不會報錯，但答案可能錯。
2. **限制步數時沒有複製 `dist`**：一輪裡走了不只一條邊，會多算路線，答案偏小。
3. **沒檢查 `dist[u] != INF`**：`INF + 負數` 會讓不可達的點看起來「可達」，在整數型別的語言甚至會溢位。
4. **以為偵測到負環就是「整張圖有負環」**：只代表「從起點可達」的負環。
5. **SPFA 沒有負環保護**：有負環時佇列永遠不會清空，程式不會結束。

## 練習

- [787. Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/)（本篇例題）
- [743. Network Delay Time](https://leetcode.com/problems/network-delay-time/)：用 Bellman-Ford 再做一次，和 Dijkstra 比較
- [1928. Minimum Cost to Reach Destination in Time](https://leetcode.com/problems/minimum-cost-to-reach-destination-in-time/)：多了時間維度
- 技巧課程：[Bellman-Ford](/patterns/bellman-ford)

下一篇：[08-6 Floyd-Warshall 演算法](/articles/08/06_floyd_warshall)，一次算出**任兩點**之間的最短距離。
