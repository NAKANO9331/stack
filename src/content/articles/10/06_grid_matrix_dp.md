---
title: 10-6. 網格動態規劃
order: 6
description: 移動方向受限的網格為 DAG，可依序填表；應用於不同路徑、障礙物、最小路徑和、三角形、下降路徑與兩人同時移動
tags:
  - 動態規劃
  - 網格 DP
  - 路徑
date: '2026-12-06'
draft: false
---

# 網格動態規劃

網格題如果**只能往右、往下**（或其他不會繞回來的方向），格子之間的依賴就沒有環，`dp[r][c]` 只依賴上面和左邊的格子——按列由上到下、每列由左到右填，就保證需要的值都算好了。

（如果可以往四個方向走，依賴會有環，就不能這樣 DP，要用 [BFS 或 Dijkstra](/articles/07/04_shortest_path)。）

## 1. 計數

### 例題 1：[62. Unique Paths](https://leetcode.com/problems/unique-paths/)

`m × n` 的網格，從左上走到右下，只能往右或往下，有幾條路？到 `(r, c)` 的最後一步來自上面或左邊：`dp[r][c] = dp[r − 1][c] + dp[r][c − 1]`。

```python
def unique_paths(m, n):
    dp = [1] * n                             # 第一列只有一種走法
    for _ in range(1, m):
        for c in range(1, n):
            dp[c] += dp[c - 1]               # dp[c]（上面）+ dp[c − 1]（左邊）
    return dp[-1]
```

（數學解：總共走 `m − 1` 步下、`n − 1` 步右，答案是 `C(m + n − 2, m − 1)`。）

### 例題 2：[63. Unique Paths II](https://leetcode.com/problems/unique-paths-ii/)

有障礙物（`1`）的格子不能走。障礙物格子的 `dp` 設成 0。

```python
def unique_paths_with_obstacles(grid):
    n = len(grid[0])
    dp = [0] * n
    dp[0] = 1
    for row in grid:
        for c in range(n):
            if row[c] == 1:
                dp[c] = 0
            elif c > 0:
                dp[c] += dp[c - 1]
    return dp[-1]
```

注意起點本身是障礙物時，第一列處理時就會把 `dp[0]` 設成 0，答案自然是 0。

## 2. 最佳化

### 例題 3：[64. Minimum Path Sum](https://leetcode.com/problems/minimum-path-sum/)

每格有成本，從左上走到右下（只能右、下）的最小總成本。

<array-viz data-id="dp-min-path"></array-viz>

```python
def min_path_sum(grid):
    rows, cols = len(grid), len(grid[0])
    INF = float('inf')
    dp = [INF] * cols
    dp[0] = 0
    for r in range(rows):
        for c in range(cols):
            left = dp[c - 1] if c > 0 else INF
            dp[c] = min(dp[c], left) + grid[r][c]      # dp[c] 這時還是上面那一格
    return dp[-1]
```

C++ 版本：

```cpp
int minPathSum(const vector<vector<int>>& grid) {
    int rows = grid.size(), cols = grid[0].size();
    vector<long long> dp(cols, LLONG_MAX / 2);
    dp[0] = 0;
    for (int r = 0; r < rows; r++)
        for (int c = 0; c < cols; c++)
            dp[c] = min(dp[c], c > 0 ? dp[c - 1] : LLONG_MAX / 2) + grid[r][c];
    return (int)dp[cols - 1];
}
```

### 例題 4：[120. Triangle](https://leetcode.com/problems/triangle/)

三角形從頂端走到底，每步可以走到下一列相鄰的兩個數之一，求最小路徑和。**由下往上**算更簡單：最底下一列就是初始值，每一格 = 自己 + 下面兩個中較小的，最後頂端就是答案，不用處理邊界。

```python
def minimum_total(triangle):
    dp = triangle[-1][:]
    for row in reversed(triangle[:-1]):
        for i in range(len(row)):
            dp[i] = row[i] + min(dp[i], dp[i + 1])
    return dp[0]
```

### 例題 5：[931. Minimum Falling Path Sum](https://leetcode.com/problems/minimum-falling-path-sum/)

`n × n` 矩陣，從第一列任一格開始，每次往下一列的左下、正下、右下走，求最小路徑和。

```python
def min_falling_path_sum(matrix):
    n = len(matrix)
    dp = matrix[0][:]
    for r in range(1, n):
        dp = [matrix[r][c] + min(dp[max(c - 1, 0):min(c + 2, n)]) for c in range(n)]
    return min(dp)
```

## 3. 進階：兩人同時移動

### 例題 6：[741. Cherry Pickup](https://leetcode.com/problems/cherry-pickup/)

`n × n` 網格，`1` 是櫻桃、`0` 空、`−1` 障礙。從左上走到右下（右、下），再走回左上（左、上），經過的櫻桃會被摘走（只能摘一次），最多摘幾顆？走不到回傳 0。

走回來等於再從左上走一次到右下。關鍵是讓**兩個人同時走**：走了 `t` 步時，兩人都在 `r + c = t` 的斜線上，所以狀態只需要 `(t, r1, r2)`，各自的欄就是 `t − r`。兩人在同一格時櫻桃只算一次。

```python
def cherry_pickup(grid):
    n = len(grid)
    NEG = float('-inf')
    dp = [[NEG] * n for _ in range(n)]       # dp[r1][r2]：走了 t 步、兩人分別在第 r1、r2 列
    dp[0][0] = grid[0][0]
    for t in range(1, 2 * n - 1):
        new = [[NEG] * n for _ in range(n)]
        for r1 in range(max(0, t - n + 1), min(n, t + 1)):
            c1 = t - r1
            if grid[r1][c1] == -1:
                continue
            for r2 in range(r1, min(n, t + 1)):          # 對稱，只算 r1 <= r2
                c2 = t - r2
                if grid[r2][c2] == -1:
                    continue
                best = NEG
                for a in (r1 - 1, r1):                   # 兩人上一步各自來自上面或左邊
                    for b in (r2 - 1, r2):
                        if a >= 0 and b >= 0:
                            best = max(best, dp[min(a, b)][max(a, b)])
                if best == NEG:
                    continue
                gain = grid[r1][c1] + (grid[r2][c2] if r1 != r2 else 0)
                new[r1][r2] = best + gain
        dp = new
    return max(0, dp[n - 1][n - 1])
```

（兩人可以互換身分，所以只保存 `r1 ≤ r2` 的一半；讀取上一步時用 `min`、`max` 把 `(a, b)` 換成這個順序。）

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 單一路徑（m × n） | O(mn) | O(n) |
| 兩人同時移動（n × n） | O(n³) | O(n²) |

## 5. 常見錯誤

1. **可以往四個方向走還用 DP**：依賴有環，要用最短路徑演算法。
2. **第一列、第一欄沒有特別處理**：它們只能從一個方向來。
3. **障礙物格子沒有設成 0**（計數）或 ∞（最小值）。
4. **一維滾動時忘了 `dp[c]` 在更新前代表「上面那一格」**：順序很重要。
5. **兩人同走時重複計算同一格**：在同一格時只算一次。

## 練習

- [62](https://leetcode.com/problems/unique-paths/)、[63](https://leetcode.com/problems/unique-paths-ii/)、[64](https://leetcode.com/problems/minimum-path-sum/)、[120](https://leetcode.com/problems/triangle/)、[931](https://leetcode.com/problems/minimum-falling-path-sum/)、[741](https://leetcode.com/problems/cherry-pickup/)（本篇例題）
- [221. Maximal Square](https://leetcode.com/problems/maximal-square/)：見[單調堆疊章](/articles/06/03_rectangle_area)的 DP 解
- [1594. Maximum Non Negative Product in a Matrix](https://leetcode.com/problems/maximum-non-negative-product-in-a-matrix/)：同時記最大和最小

下一篇：[10-7 狀態壓縮動態規劃](/articles/10/07_bitmask_dp)。
