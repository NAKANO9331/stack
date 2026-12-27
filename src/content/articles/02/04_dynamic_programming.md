---
title: 02-4. 動態規劃入門
order: 4
description: 以費氏數列與最小路徑和說明最佳子結構與重疊子問題，並示範由暴力遞迴、記憶化、填表到壓縮空間的推導流程
tags:
  - 動態規劃
  - 記憶化搜尋
  - 入門
date: '2026-12-06'
draft: false
---

# 動態規劃入門

本篇說明 DP 的**基本推導流程**；背包、區間、序列、樹形與狀態壓縮等題型見[第 10 章](/articles/10/00_introduction)。

## 1. 兩個條件

一個問題能用 DP，需要：

1. **最佳子結構**：大問題的最佳解，由子問題的最佳解組成。
2. **重疊子問題**：同一個子問題會被重複用到。

只有 1 沒有 2，就是[分治](/articles/02/03_divide_and_conquer)；兩個都有，就是 DP。

## 2. 推導流程：四個版本

以費氏數列 `F(0) = 0, F(1) = 1, F(n) = F(n − 1) + F(n − 2)` 為例。

**第一步：暴力遞迴**（直接翻譯定義）。`F(n − 2)` 會在 `F(n)` 和 `F(n − 1)` 裡各算一次，總共 `O(2ⁿ)`。

```python
def fib_naive(n):
    return n if n < 2 else fib_naive(n - 1) + fib_naive(n - 2)
```

**第二步：加快取**（記憶化搜尋）。每個 `F(k)` 只算一次，`O(n)`。

```python
from functools import lru_cache


@lru_cache(maxsize=None)
def fib_memo(n):
    return n if n < 2 else fib_memo(n - 1) + fib_memo(n - 2)
```

**第三步：改成填表**（由小到大）。沒有遞迴，不會超過遞迴深度。

```python
def fib_table(n):
    if n < 2:
        return n
    dp = [0] * (n + 1)
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]
```

**第四步：壓縮空間**。只用到前兩個，留兩個變數。

```python
def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

實際解題時，常常直接寫第三或第四步；但遇到難的題目，**從第一步開始**最不容易出錯。

## 3. 二維範例

### 例題：[64. Minimum Path Sum](https://leetcode.com/problems/minimum-path-sum/)

網格每格有成本，從左上走到右下，只能往右或往下，求最小總成本。

**暴力遞迴**：到 `(r, c)` 的最小成本 = 自己的成本 + min(到上面的, 到左邊的)。

```python
def min_path_memo(grid):
    @lru_cache(maxsize=None)
    def best(r, c):
        if r == 0 and c == 0:
            return grid[0][0]
        options = []
        if r > 0:
            options.append(best(r - 1, c))
        if c > 0:
            options.append(best(r, c - 1))
        return grid[r][c] + min(options)
    return best(len(grid) - 1, len(grid[0]) - 1)
```

**填表**：依序填每一列，每格需要的上面、左邊都已經算好了。

```python
def min_path_table(grid):
    rows, cols = len(grid), len(grid[0])
    dp = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if r == 0 and c == 0:
                dp[r][c] = grid[0][0]
            elif r == 0:
                dp[r][c] = dp[r][c - 1] + grid[r][c]
            elif c == 0:
                dp[r][c] = dp[r - 1][c] + grid[r][c]
            else:
                dp[r][c] = min(dp[r - 1][c], dp[r][c - 1]) + grid[r][c]
    return dp[-1][-1]
```

C++ 版本：

```cpp
int minPathTable(const vector<vector<int>>& g) {
    int R = g.size(), C = g[0].size();
    vector<vector<int>> dp(R, vector<int>(C));
    for (int r = 0; r < R; r++)
        for (int c = 0; c < C; c++) {
            if (r == 0 && c == 0) dp[r][c] = g[0][0];
            else if (r == 0) dp[r][c] = dp[r][c - 1] + g[r][c];
            else if (c == 0) dp[r][c] = dp[r - 1][c] + g[r][c];
            else dp[r][c] = min(dp[r - 1][c], dp[r][c - 1]) + g[r][c];
        }
    return dp[R - 1][C - 1];
}
```

## 4. DP 的設計步驟

1. **狀態**：`dp[...]` 的精確定義。
2. **轉移**：如何由更小的狀態算出來？（通常想「最後一步」）
3. **初始值**：最小的狀態是多少？
4. **順序**：如何填，才能保證需要的值都已經算好？
5. **答案**：在哪一格？

這五個問題在[第 10 章總覽](/articles/10/00_introduction)有更詳細的說明與例子。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 費氏數列：暴力遞迴 | O(2ⁿ) | O(n) |
| 費氏數列：記憶化、填表 | O(n) | O(n) |
| 費氏數列：壓縮空間 | O(n) | O(1) |
| 最小路徑和（m × n） | O(mn) | O(mn)，可壓縮至 O(n) |

## 6. 常見錯誤

1. **沒有重疊子問題卻硬用 DP**：多花記憶體，沒有優點。
2. **記憶化搜尋的參數包含可變物件**（例如 list）：`lru_cache` 無法雜湊；要轉成 tuple。
3. **填表順序錯誤**：用到還沒算的格子。
4. **遞迴太深**：Python 預設約 1000 層，大輸入改用填表。

## 練習

- [509. Fibonacci Number](https://leetcode.com/problems/fibonacci-number/)、[64. Minimum Path Sum](https://leetcode.com/problems/minimum-path-sum/)（本篇例題）
- [70. Climbing Stairs](https://leetcode.com/problems/climbing-stairs/)、[198. House Robber](https://leetcode.com/problems/house-robber/)：[第 10 章](/articles/10/01_one_dimensional_dp)
- 技巧課程：[線性 DP](/patterns/dp-linear)

下一篇：[02-5 貪心法入門](/articles/02/05_greedy)。
