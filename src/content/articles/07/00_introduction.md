---
title: 07-0. 網格圖總覽
order: 0
description: 網格不需要建圖，由座標與方向即可得到相鄰格；整理方向、邊界、標記方式與本章各篇的主題
tags:
  - grid
  - 網格圖
  - 基礎概念
date: '2026-12-06'
draft: false
---

# 網格圖總覽

迷宮、島嶼、棋盤與地圖等以二維陣列表示的問題，皆可視為[圖](/articles/08/00_introduction)：

- **節點**：每個格子 `(r, c)`。
- **邊**：相鄰的格子之間（通常是上下左右四個方向）。

網格**不需要明確建圖**，由座標與方向即可計算相鄰格。本章說明如何將[第 8 章](/articles/08/01_dfs_bfs_cycle)的 DFS、BFS 與最短路徑應用於網格，並處理其特有的細節。

## 1. 方向與邊界

四個方向（上下左右）：

```python
DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
# 八個方向（含對角線）再加上：
DIRS8 = DIRS4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def neighbors(r, c, rows, cols, dirs=DIRS4):
    """產生 (r, c) 在網格內的所有鄰居座標。"""
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            yield nr, nc
```

重點是**先檢查邊界再存取**：`grid[nr][nc]` 在越界時，Python 的負數索引會悄悄繞到另一端，不會報錯，答案就悄悄錯了。所以必須寫 `0 <= nr < rows`，不要依賴例外。

C++ 版本：

```cpp
const int dr[4] = {1, -1, 0, 0};
const int dc[4] = {0, 0, 1, -1};
// 使用時：
// for (int k = 0; k < 4; k++) {
//     int nr = r + dr[k], nc = c + dc[k];
//     if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
// }
```

## 2. 走訪標記的三種方式

| 方法 | 做法 | 優點 | 缺點 |
|---|---|---|---|
| 額外的 `visited` | 另開一個同大小的布林陣列 | 不改輸入、最安全 | 多用一份空間 |
| 原地標記 | 走過的格子直接改成另一個值（例如 `'1'` 改成 `'0'`） | 省空間、程式短 | 會破壞輸入，題目還要用到原值時不能用 |
| 集合 | `seen = set()`，存 `(r, c)` | 格子很稀疏、網格很大時省空間 | 常數較大 |

BFS 的規則一樣：**放進佇列時就標記**，不要等取出來才標記。

## 3. 兩個基本模板

DFS：算一個區域有幾格（用堆疊，避免遞迴太深）。

```python
def region_size(grid, r, c, land='1'):
    """從 (r, c) 出發，數出相連的 land 格子數（不修改 grid）。"""
    rows, cols = len(grid), len(grid[0])
    if grid[r][c] != land:
        return 0
    seen = {(r, c)}
    stack = [(r, c)]
    while stack:
        x, y = stack.pop()
        for nx, ny in neighbors(x, y, rows, cols):
            if grid[nx][ny] == land and (nx, ny) not in seen:
                seen.add((nx, ny))
                stack.append((nx, ny))
    return len(seen)
```

BFS：算起點到每個格子的最少步數（`#` 是牆）。

```python
from collections import deque


def grid_distances(grid, start, wall='#'):
    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    dist[start[0]][start[1]] = 0
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for nx, ny in neighbors(x, y, rows, cols):
            if grid[nx][ny] != wall and dist[nx][ny] == -1:
                dist[nx][ny] = dist[x][y] + 1
                queue.append((nx, ny))
    return dist
```

## 4. 實作技巧

- **座標壓成一個整數**：`id = r * cols + c`，還原用 `divmod(id, cols)`。需要把格子放進並查集、或只想存一個整數時相當實用。
- **八方向**：把 `DIRS4` 換成 `DIRS8`，其餘不變（例如 [1091](/articles/08/01_dfs_bfs_cycle)）。
- **邊界當成起點**：要找「碰到邊界的區域」時，從邊界格子出發往內搜，比對每個區域檢查是否碰到邊界簡單（見下一篇的 130、417）。
- **反過來想**：問「誰能到終點」時，從終點反向搜尋常常比對每個起點各搜一次便宜得多。

## 5. 本章的地圖

| 問題 | 方法 | 文章 |
|---|---|---|
| 一塊一塊的區域：島嶼數、面積、被包圍的區域 | DFS／BFS 連通區域 | [07-1](/articles/07/01_dfs_bfs_basics) |
| 要找出所有走法、路徑、拼字 | 回溯 | [07-2](/articles/07/02_backtracking) |
| 許多起點同時擴散；狀態不只是位置 | 多源 BFS、狀態空間 BFS | [07-3](/articles/07/03_multi_source_bfs) |
| 每格的成本不同、要最小成本或「最大的最小值」 | Dijkstra、二分搜尋 + BFS | [07-4](/articles/07/04_shortest_path) |

學習順序就是表格由上往下。權重的最短路徑也可以回頭看[最短路徑如何選擇](/articles/08/07_shortest_path_choice)。

## 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 走訪整個 m × n 網格 | O(mn) | O(mn) |

## 小結

- 格子 = 節點，相鄰 = 邊，**不用建圖**。
- 檢查邊界要在存取之前；標記走過要在入佇列（入堆疊）時。
- 先判斷「要的是區域、路徑，還是最少成本」，再選 DFS、回溯、BFS 或 Dijkstra。

下一篇：[07-1 連通區域](/articles/07/01_dfs_bfs_basics)。
