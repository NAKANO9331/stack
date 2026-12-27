---
title: 07-1. 連通區域
order: 1
description: 以 DFS 與 BFS 求出網格的連通區域，應用於 Flood Fill、島嶼數量、最大面積、被包圍的區域、封閉島嶼與邊界反向搜尋
tags:
  - grid
  - DFS
  - BFS
  - Flood Fill
  - 連通區域
date: '2026-12-06'
draft: false
---

# 連通區域

網格上「上下左右相連、性質相同」的格子，構成一塊**連通區域**。這一類題目的共同做法：

> 依序掃描每個格子；遇到屬於目標且尚未走訪的格子時，由該格走訪整個區域，並標記所有走訪過的格子。

啟動走訪的次數即為區域數量，每次走訪的格數即為區域面積。此問題等同於求[圖的連通分量](/articles/08/01_dfs_bfs_cycle)。

下面的演示掃描一張 4×5 的地圖，每發現一座新的島嶼，即走訪整座島並標示為同一顏色：

<graph-viz data-id="grid-flood"></graph-viz>

本篇的例題共用以下**走訪單一區域**的函式：

```python
DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def collect_region(grid, r, c, seen, same):
    """從 (r, c) 出發，走遍所有相連且 same(格子的值) 為真的格子，回傳這塊區域的座標列表。
    seen 是共用的「走過的座標」集合，會被修改。"""
    rows, cols = len(grid), len(grid[0])
    seen.add((r, c))
    stack, cells = [(r, c)], []
    while stack:
        x, y = stack.pop()
        cells.append((x, y))
        for dx, dy in DIRS4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols and (nx, ny) not in seen and same(grid[nx][ny]):
                seen.add((nx, ny))
                stack.append((nx, ny))
    return cells
```

## 1. 例題

### 例題 1：[733. Flood Fill](https://leetcode.com/problems/flood-fill/)

`image` 是一張圖，從 `(sr, sc)` 開始，把和起點**同顏色且相連**的所有格子改成 `color`，回傳新圖。

陷阱：如果新顏色和舊顏色**相同**，什麼都不用做。這一點在「直接改色當作標記」的寫法裡特別重要：改完的顏色和原本一樣，就分不出走過沒有，會無窮迴圈。本篇的寫法用 `seen` 記錄，不會出這個問題，但提早回傳仍然省掉一次複製。

```python
def flood_fill(image, sr, sc, color):
    old = image[sr][sc]
    if old == color:
        return image
    result = [row[:] for row in image]
    cells = collect_region(image, sr, sc, set(), lambda v: v == old)
    for x, y in cells:
        result[x][y] = color
    return result
```

### 例題 2：[200. Number of Islands](https://leetcode.com/problems/number-of-islands/)

`'1'` 是陸地、`'0'` 是水，問有幾座島。每發現一塊沒走過的陸地，島嶼數加 1，然後把整座島走完。

```python
def num_islands(grid):
    seen, count = set(), 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == '1' and (r, c) not in seen:
                count += 1
                collect_region(grid, r, c, seen, lambda v: v == '1')
    return count
```

### 例題 3：[695. Max Area of Island](https://leetcode.com/problems/max-area-of-island/)

和上題一樣，但問最大那座島有幾格：走完一座島時，格子數就是面積。

```python
def max_area_of_island(grid):
    seen, best = set(), 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == 1 and (r, c) not in seen:
                best = max(best, len(collect_region(grid, r, c, seen, lambda v: v == 1)))
    return best
```

### 例題 4：[130. Surrounded Regions](https://leetcode.com/problems/surrounded-regions/)

`board` 裡有 `'X'` 和 `'O'`。被 `'X'` 完全包圍的 `'O'` 區域要被改成 `'X'`；只要區域裡有任何一格在**邊界**，或和邊界上的 `'O'` 相連，就不算被包圍。

**反向思考**：與其對每塊 `'O'` 檢查「有沒有碰到邊界」，不如**從邊界上的 `'O'` 出發**，把能走到的 `'O'` 全部標成安全。剩下沒被標到的 `'O'`，就是被包圍的。

```python
def solve(board):
    """原地修改 board。"""
    rows, cols = len(board), len(board[0])
    safe = set()
    for r in range(rows):
        for c in range(cols):
            on_border = r in (0, rows - 1) or c in (0, cols - 1)
            if on_border and board[r][c] == 'O' and (r, c) not in safe:
                collect_region(board, r, c, safe, lambda v: v == 'O')
    for r in range(rows):
        for c in range(cols):
            if board[r][c] == 'O' and (r, c) not in safe:
                board[r][c] = 'X'
```

### 例題 5：[1254. Number of Closed Islands](https://leetcode.com/problems/number-of-closed-islands/)

這題**反過來**：`0` 是陸地、`1` 是水。**封閉島嶼**是完全被水包圍、沒有任何一格碰到邊界的島。做法和 130 一樣：先把「碰到邊界的陸地」全部走過、標成不算，之後再數剩下的島。

```python
def closed_island(grid):
    rows, cols = len(grid), len(grid[0])
    seen = set()
    for r in range(rows):
        for c in range(cols):
            on_border = r in (0, rows - 1) or c in (0, cols - 1)
            if on_border and grid[r][c] == 0 and (r, c) not in seen:
                collect_region(grid, r, c, seen, lambda v: v == 0)    # 碰到邊界的陸地，不算封閉
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 0 and (r, c) not in seen:
                count += 1
                collect_region(grid, r, c, seen, lambda v: v == 0)
    return count
```

### 例題 6：[417. Pacific Atlantic Water Flow](https://leetcode.com/problems/pacific-atlantic-water-flow/)

`heights` 是高度圖，水可以從一格流到**相鄰且高度不高於它**的格子。太平洋在左、上邊緣，大西洋在右、下邊緣。找出所有「水既能流到太平洋、也能流到大西洋」的格子。

對每個格子往下流到邊緣太慢。**反過來**：從海洋邊緣出發，**往上爬**（走到高度大於等於目前格子的鄰居），能爬到的格子，就是能流到那片海的格子。對兩片海各做一次，取交集。

```python
def pacific_atlantic(heights):
    rows, cols = len(heights), len(heights[0])

    def reachable(starts):
        seen = set(starts)
        stack = list(starts)
        while stack:
            x, y = stack.pop()
            for dx, dy in DIRS4:
                nx, ny = x + dx, y + dy
                if (0 <= nx < rows and 0 <= ny < cols and (nx, ny) not in seen
                        and heights[nx][ny] >= heights[x][y]):
                    seen.add((nx, ny))
                    stack.append((nx, ny))
        return seen

    pacific = [(r, 0) for r in range(rows)] + [(0, c) for c in range(cols)]
    atlantic = [(r, cols - 1) for r in range(rows)] + [(rows - 1, c) for c in range(cols)]
    both = reachable(pacific) & reachable(atlantic)
    return [list(p) for p in sorted(both)]
```

## 2. DFS 與 BFS 的選擇

在連通區域問題裡，兩者**答案一樣**（只要走遍整塊，順序不影響結果）。選擇的依據：

- 網格很大、區域很長時，遞迴版 DFS 可能超過遞迴深度；用上面的堆疊版或 BFS 較安全。
- 需要「距離」時用 [BFS](/articles/07/03_multi_source_bfs)。

## 3. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 所有例題（m × n） | O(mn) | O(mn) |

每個格子最多走訪一次；空間為標記陣列與遞迴或佇列的最大深度。

## 4. 常見錯誤

1. **邊界檢查寫在存取之後**，或漏掉負數：Python 的負索引不報錯，答案會悄悄錯誤。
2. **入堆疊／佇列時沒有標記走過**：同一格被放進去許多次，嚴重時逾時。
3. **字元和整數混用**：200 的格子是字串 `'1'`，695 是整數 `1`，比較時別寫錯。
4. **修改輸入**：原地標記很方便，但題目之後還要用原本的值時，會出錯。
5. **130、1254 沒有從邊界反向搜**，而是對每塊區域各自檢查，容易漏掉「和邊界相連」的情況。

## 練習

- [733. Flood Fill](https://leetcode.com/problems/flood-fill/)、[200. Number of Islands](https://leetcode.com/problems/number-of-islands/)、[695. Max Area of Island](https://leetcode.com/problems/max-area-of-island/)、[130. Surrounded Regions](https://leetcode.com/problems/surrounded-regions/)、[1254. Number of Closed Islands](https://leetcode.com/problems/number-of-closed-islands/)、[417. Pacific Atlantic Water Flow](https://leetcode.com/problems/pacific-atlantic-water-flow/)（本篇例題）
- [463. Island Perimeter](https://leetcode.com/problems/island-perimeter/)：不需要搜尋，數相鄰關係就行
- [827. Making A Large Island](https://leetcode.com/problems/making-a-large-island/)：先給每座島編號、記錄面積
- 技巧課程：[網格 DFS（連通區塊）](/patterns/grid-dfs)

下一篇：[07-2 網格回溯](/articles/07/02_backtracking)，處理需要列舉所有路徑的問題。
