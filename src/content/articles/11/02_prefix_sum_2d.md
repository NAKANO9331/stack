---
title: 11-2. 二維前綴和與二維差分
order: 2
description: 以排容原理計算矩形區域和與矩形加值，並將二維問題降為一維，求解目標和子矩陣與不超過 k 的最大矩形和
tags:
  - 前綴和
  - 二維前綴和
  - 差分陣列
  - 矩陣
date: '2026-12-06'
draft: false
---

# 二維前綴和與二維差分

## 1. 二維前綴和

定義 `P[r][c]` = 左上角 `(0, 0)` 到右下角 `(r − 1, c − 1)` 這個矩形的總和（多開一列一欄，`P[0][*] = P[*][0] = 0`）。

**建表**（排容）：

```
P[r + 1][c + 1] = P[r][c + 1] + P[r + 1][c] − P[r][c] + matrix[r][c]
```

上面一塊加左邊一塊，左上角被加了兩次，要減掉一次。

**查詢**：矩形 `(r1, c1)` 到 `(r2, c2)`（含）的和：

```
P[r2 + 1][c2 + 1] − P[r1][c2 + 1] − P[r2 + 1][c1] + P[r1][c1]
```

整塊減掉上面、減掉左邊，左上角被減了兩次，要加回來。

### 例題 1：[304. Range Sum Query 2D - Immutable](https://leetcode.com/problems/range-sum-query-2d-immutable/)

```python
class NumMatrix:
    def __init__(self, matrix):
        rows, cols = len(matrix), len(matrix[0])
        self.P = [[0] * (cols + 1) for _ in range(rows + 1)]
        for r in range(rows):
            for c in range(cols):
                self.P[r + 1][c + 1] = self.P[r][c + 1] + self.P[r + 1][c] - self.P[r][c] + matrix[r][c]

    def sum_region(self, r1, c1, r2, c2):
        P = self.P
        return P[r2 + 1][c2 + 1] - P[r1][c2 + 1] - P[r2 + 1][c1] + P[r1][c1]
```

C++ 版本：

```cpp
class NumMatrix {
    vector<vector<long long>> P;
public:
    NumMatrix(const vector<vector<int>>& m) : P(m.size() + 1, vector<long long>(m[0].size() + 1, 0)) {
        for (size_t r = 0; r < m.size(); r++)
            for (size_t c = 0; c < m[0].size(); c++)
                P[r + 1][c + 1] = P[r][c + 1] + P[r + 1][c] - P[r][c] + m[r][c];
    }
    long long sumRegion(int r1, int c1, int r2, int c2) {
        return P[r2 + 1][c2 + 1] - P[r1][c2 + 1] - P[r2 + 1][c1] + P[r1][c1];
    }
};
```

### 例題 2：[1314. Matrix Block Sum](https://leetcode.com/problems/matrix-block-sum/)

`answer[r][c]` = 以 `(r, c)` 為中心、半徑 `k` 的方塊（超出邊界的部分截掉）的總和。每格都是一次矩形查詢。

```python
def matrix_block_sum(mat, k):
    rows, cols = len(mat), len(mat[0])
    nm = NumMatrix(mat)
    return [[nm.sum_region(max(0, r - k), max(0, c - k), min(rows - 1, r + k), min(cols - 1, c + k))
             for c in range(cols)] for r in range(rows)]
```

## 2. 二維差分

把矩形 `(r1, c1)`～`(r2, c2)` 全部加 `v`，在差分陣列上改**四個角**：

```
D[r1][c1] += v
D[r1][c2 + 1] −= v
D[r2 + 1][c1] −= v
D[r2 + 1][c2 + 1] += v
```

最後對 `D` 做二維前綴和，就得到結果。

### 例題 3：[2536. Increment Submatrices by One](https://leetcode.com/problems/increment-submatrices-by-one/)

`n × n` 的零矩陣，每個查詢 `[r1, c1, r2, c2]` 把那個子矩陣全部加 1，回傳最後的矩陣。

```python
def range_add_queries(n, queries):
    D = [[0] * (n + 1) for _ in range(n + 1)]
    for r1, c1, r2, c2 in queries:
        D[r1][c1] += 1
        D[r1][c2 + 1] -= 1
        D[r2 + 1][c1] -= 1
        D[r2 + 1][c2 + 1] += 1
    out = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            up = out[r - 1][c] if r else 0
            left = out[r][c - 1] if c else 0
            diag = out[r - 1][c - 1] if r and c else 0
            out[r][c] = D[r][c] + up + left - diag
    return out
```

## 3. 將二維問題降為一維

許多「子矩陣」的題目，可以**列舉上下邊界** `top`、`bottom`，把這幾列每一欄加起來，變成一個一維陣列；子矩陣就對應這個陣列的一段子陣列。時間 `O(rows² × cols × 一維問題的成本)`。

### 例題 4：[1074. Number of Submatrices That Sum to Target](https://leetcode.com/problems/number-of-submatrices-that-sum-to-target/)

有幾個子矩陣的和等於 `target`？列舉上下邊界後，一維問題就是 [560 題](/articles/11/01_prefix_sum)（前綴和＋雜湊表）。

```python
from collections import defaultdict


def num_submatrix_sum_target(matrix, target):
    rows, cols = len(matrix), len(matrix[0])
    total = 0
    for top in range(rows):
        col_sum = [0] * cols
        for bottom in range(top, rows):
            for c in range(cols):
                col_sum[c] += matrix[bottom][c]
            count = defaultdict(int)
            count[0] = 1
            s = 0
            for x in col_sum:
                s += x
                total += count[s - target]
                count[s] += 1
    return total
```

### 例題 5：[363. Max Sum of Rectangle No Larger Than K](https://leetcode.com/problems/max-sum-of-rectangle-no-larger-than-k/)

找和**不超過 `k`** 的最大子矩陣和。壓成一維之後的問題：子陣列和 ≤ `k` 的最大值，也就是對每個前綴和 `s`，找之前**最小的、≥ `s − k`** 的前綴和。用一個排序好的串列加二分搜尋。

```python
import bisect


def max_sum_submatrix(matrix, k):
    rows, cols = len(matrix), len(matrix[0])
    best = float('-inf')
    for top in range(rows):
        col_sum = [0] * cols
        for bottom in range(top, rows):
            for c in range(cols):
                col_sum[c] += matrix[bottom][c]
            seen = [0]                       # 排序好的前綴和
            s = 0
            for x in col_sum:
                s += x
                i = bisect.bisect_left(seen, s - k)
                if i < len(seen):
                    best = max(best, s - seen[i])
                bisect.insort(seen, s)
    return best
```

（`insort` 是 O(n)；需要更快時用平衡樹，例如 `sortedcontainers.SortedList`。）

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 二維前綴和 | 建立 O(mn)，查詢 O(1) | O(mn) |
| 二維差分 | 更新 O(1)，還原 O(mn) | O(mn) |
| 和為 target 的子矩陣 | O(m²n) | O(n) |
| 不超過 k 的最大矩形和 | O(m² · n log n) | O(n) |

## 5. 常見錯誤

1. **排容的加減號寫錯**：建表減左上，查詢加回左上。
2. **查詢時忘了 +1**：前綴和陣列多一列一欄，右下角是 `P[r2 + 1][c2 + 1]`。
3. **二維差分只改兩個角**：要改四個。
4. **壓成一維時，下邊界移動沒有累加**：`col_sum` 要在固定 `top` 時逐列累加，而不是每次重新算。
5. **363 題用滑動視窗**：有負數，不能用。

## 練習

- [304](https://leetcode.com/problems/range-sum-query-2d-immutable/)、[1314](https://leetcode.com/problems/matrix-block-sum/)、[2536](https://leetcode.com/problems/increment-submatrices-by-one/)、[1074](https://leetcode.com/problems/number-of-submatrices-that-sum-to-target/)、[363](https://leetcode.com/problems/max-sum-of-rectangle-no-larger-than-k/)（本篇例題）
- [1277. Count Square Submatrices with All Ones](https://leetcode.com/problems/count-square-submatrices-with-all-ones/)：可以用二維前綴和，也可以用 DP
- [85. Maximal Rectangle](https://leetcode.com/problems/maximal-rectangle/)：[單調堆疊](/articles/06/03_rectangle_area)的做法

下一篇：[11-3 堆積與優先佇列](/articles/11/03_heap_intro)。
