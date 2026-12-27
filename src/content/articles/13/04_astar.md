---
title: 13-4. A* 搜尋演算法 (*)
order: 4
description: 在 Dijkstra 中加入啟發函數 h，以 f = g + h 決定展開順序；說明可接納性與一致性，並應用於網格與拼圖
tags:
  - 貪心
  - A*
  - 最短路徑
  - 啟發式搜尋
date: '2026-12-06'
draft: false
---

# A* 搜尋演算法 (*)

[Dijkstra](/articles/08/04_dijkstra) 每次展開與起點距離最小的節點，因此會往**所有方向**均勻擴展。A* 利用終點位置的估計值，優先展開較可能通往終點的節點。

## 1. 評估函數

- `g(v)`：從起點到 `v` 已經走的實際距離（和 Dijkstra 一樣）。
- `h(v)`：從 `v` 到終點的**估計**距離（啟發函數）。
- 每次展開 `f(v) = g(v) + h(v)` 最小的點。

<array-viz data-id="astar-grid"></array-viz>

| | 展開順序 | 保證最短？ |
| --- | --- | --- |
| BFS | 步數（無權） | 是（無權圖） |
| Dijkstra | `g` | 是 |
| 貪心最佳優先 | `h` | **否** |
| A* | `g + h` | 是（h 可接納時） |

`h ≡ 0` 時 A* 就是 Dijkstra。

## 2. 啟發函數的條件

**可接納（admissible）**：`h(v) ≤ v 到終點的真實距離`，永遠不高估。

為什麼需要？假設終點第一次被取出時的距離 `g(goal)` 不是最短，最短路上必定還有某個點 `u` 在堆積裡，`f(u) = g(u) + h(u) ≤ g(u) + 真實剩餘 = 最短距離 < g(goal) = f(goal)`，那 `u` 應該先被取出，矛盾。

**一致（consistent）**：每條邊 `u → v`（長度 `w`）都滿足 `h(u) ≤ w + h(v)`（三角不等式）。一致 ⇒ 可接納，而且每個點**第一次被取出時就是最短距離**，可以像 Dijkstra 一樣用 `closed` 集合，不必重複展開。

常用的啟發函數（網格）：

| 移動方式 | h |
| --- | --- |
| 上下左右 | 曼哈頓距離 `|dx| + |dy|` |
| 八方向、每步長 1 | 切比雪夫距離 `max(|dx|, |dy|)` |
| 任意方向 | 歐幾里得距離 |

用錯會出事：八方向移動卻用曼哈頓距離（斜走一步，曼哈頓距離少 2，但只花 1），h 會**高估**，結果可能不是最短。

## 3. 實作

```python
import heapq


def astar(start, goal, neighbors, h):
    """neighbors(v) 產生 (u, w)；回傳最短距離，到不了回傳 -1。h 需為一致的啟發函數。"""
    g = {start: 0}
    pq = [(h(start), 0, start)]
    closed = set()
    while pq:
        f, d, v = heapq.heappop(pq)
        if v in closed:
            continue
        if v == goal:
            return d
        closed.add(v)
        for u, w in neighbors(v):
            nd = d + w
            if nd < g.get(u, float('inf')):
                g[u] = nd
                heapq.heappush(pq, (nd + h(u), nd, u))
    return -1
```

```cpp
// 網格版：0 可以走、1 是牆，上下左右移動，h = 曼哈頓距離
int astarGrid(const vector<vector<int>> &grid, pair<int, int> s, pair<int, int> t) {
    int R = grid.size(), C = grid[0].size();
    auto h = [&](int r, int c) { return abs(r - t.first) + abs(c - t.second); };
    vector<vector<int>> g(R, vector<int>(C, INT_MAX));
    priority_queue<tuple<int, int, int, int>, vector<tuple<int, int, int, int>>, greater<>> pq;
    g[s.first][s.second] = 0;
    pq.push({h(s.first, s.second), 0, s.first, s.second});
    int dr[] = {1, -1, 0, 0}, dc[] = {0, 0, 1, -1};
    while (!pq.empty()) {
        auto [f, d, r, c] = pq.top();
        pq.pop();
        if (d > g[r][c]) continue;
        if (r == t.first && c == t.second) return d;
        for (int k = 0; k < 4; k++) {
            int nr = r + dr[k], nc = c + dc[k];
            if (nr < 0 || nr >= R || nc < 0 || nc >= C || grid[nr][nc]) continue;
            if (d + 1 < g[nr][nc]) {
                g[nr][nc] = d + 1;
                pq.push({d + 1 + h(nr, nc), d + 1, nr, nc});
            }
        }
    }
    return -1;
}
```

## 4. 例題

### 例題 1：[1091. Shortest Path in Binary Matrix](https://leetcode.com/problems/shortest-path-in-binary-matrix/)

`n × n` 的 0/1 矩陣，從左上到右下，可以**八方向**移動，只能走 0。路徑長度是經過的格子數。

八方向、每步長 1，所以 `h = max(|dr|, |dc|)`（切比雪夫距離）。答案是步數 + 1（算格子數）。

```python
def shortest_path_binary_matrix(grid):
    n = len(grid)
    if grid[0][0] or grid[n - 1][n - 1]:
        return -1
    goal = (n - 1, n - 1)

    def neighbors(v):
        r, c = v
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc
                if (dr or dc) and 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
                    yield (nr, nc), 1

    def h(v):
        return max(abs(v[0] - goal[0]), abs(v[1] - goal[1]))
    d = astar((0, 0), goal, neighbors, h)
    return -1 if d < 0 else d + 1
```

這題用普通 BFS 也是 O(n²)；A* 在大而空曠的網格上展開的格子少得多。

### 例題 2：[773. Sliding Puzzle](https://leetcode.com/problems/sliding-puzzle/)

2×3 的拼圖，數字 1~5 和空格 0，空格可以和相鄰的數交換。最少幾步變成 `[[1,2,3],[4,5,0]]`，不可能回傳 −1。

狀態是整個盤面（字串）。啟發函數：**每個數字到目標位置的曼哈頓距離總和**（不算 0）。每一步只移動一個數字一格，所以總和最多減少 1：一致、可接納。

```python
def sliding_puzzle(board):
    start = ''.join(str(x) for row in board for x in row)
    goal = '123450'
    adj = {0: (1, 3), 1: (0, 2, 4), 2: (1, 5), 3: (0, 4), 4: (1, 3, 5), 5: (2, 4)}
    target_pos = {ch: i for i, ch in enumerate(goal)}

    def h(s):
        total = 0
        for i, ch in enumerate(s):
            if ch != '0':
                j = target_pos[ch]
                total += abs(i // 3 - j // 3) + abs(i % 3 - j % 3)
        return total

    def neighbors(s):
        z = s.index('0')
        for k in adj[z]:
            t = list(s)
            t[z], t[k] = t[k], t[z]
            yield ''.join(t), 1
    return astar(start, goal, neighbors, h)
```

2×3 只有 720 種狀態，其中一半到不了（排列的奇偶性），A* 會把能到的一半展開完後回傳 −1。更大的拼圖（15-puzzle）就非用 A* 或 IDA* 不可。

## 5. 優點與限制

- **優點**：好的 `h` 能大幅減少展開的點；`h` 越接近真實距離（但不超過），展開越少。
- **限制**：最壞情況和 Dijkstra 一樣；需要一個好的啟發函數；只適用於**單一終點**。
- **只想要「夠好」的路徑**：可以用 `f = g + w·h`（`w > 1`），更快但不保證最短（Weighted A*）。

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 一致的啟發函數 | 最壞 O(E log V) | O(V) |

最壞情況與 Dijkstra 相同；啟發函數越接近實際距離，展開的節點越少。

## 7. 常見錯誤

1. **h 高估**：例如八方向用曼哈頓距離，結果不是最短。
2. **在放進堆積時就判斷到達終點**：要在**取出**時判斷，否則可能不是最短。
3. **h 不一致卻用 closed 集合**：一個點可能之後找到更短的路，需要允許重新展開。
4. **沒處理起點或終點本身是牆**。

## 練習

- [1091](https://leetcode.com/problems/shortest-path-in-binary-matrix/)、[773](https://leetcode.com/problems/sliding-puzzle/)（本篇例題）
- [752. Open the Lock](https://leetcode.com/problems/open-the-lock/)：h = 每個轉輪的最短轉動次數總和
- [1263. Minimum Moves to Move a Box to Their Target Location](https://leetcode.com/problems/minimum-moves-to-move-a-box-to-their-target-location/)
- 技巧課程：[Dijkstra](/patterns/dijkstra)、[BFS 最短步數](/patterns/bfs-shortest)

回到本章：[13 貪心總覽](/articles/13/00_introduction)。
