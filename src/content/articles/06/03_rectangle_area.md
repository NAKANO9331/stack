---
title: 06-3. 單調堆疊：最大矩形
order: 3
description: 以單調堆疊求出每根柱子左右第一個較矮的位置，解柱狀圖與矩陣中的最大矩形，並與最大正方形的 DP 解法對照
tags:
  - 單調堆疊
  - 矩形面積
  - 動態規劃
date: '2026-12-06'
draft: false
---

# 單調堆疊：最大矩形

## 1. 柱狀圖中最大的矩形

### 例題 1：[84. Largest Rectangle in Histogram](https://leetcode.com/problems/largest-rectangle-in-histogram/)

`heights[i]` 是寬度 1 的柱子高度，求能畫出的最大矩形面積。

**關鍵觀察**：最大矩形的高度，必定等於它範圍內**最矮的那根柱子**。所以換個方式列舉：對每根柱子 `i`，假設它是矩形裡最矮的，矩形能延伸到多寬？

- 往左延伸到**左邊第一根比它矮的柱子**之後一格。
- 往右延伸到**右邊第一根比它矮的柱子**之前一格。

這正是[上一篇](/articles/06/02_next_greater_element)的「左右第一個更小」。用一個遞增的單調堆疊，**柱子被彈出的那一刻，左右邊界同時確定**：

- 右邊界：讓它被彈出的柱子（第一根比它矮或一樣高的）。
- 左邊界：堆疊裡它下面那一根（第一根比它矮的）。

在最後加一根高度 0 的**哨兵**，保證所有柱子都會被彈出結算。

<array-viz data-id="largest-rectangle"></array-viz>

```python
def largest_rectangle_area(heights):
    h = heights + [0]                         # 哨兵
    stack = []                                # 存索引，高度由底到頂遞增
    best = 0
    for i, x in enumerate(h):
        while stack and h[stack[-1]] >= x:
            j = stack.pop()
            left = stack[-1] + 1 if stack else 0
            best = max(best, h[j] * (i - left))
        stack.append(i)
    return best
```

C++ 版本：

```cpp
int largestRectangleArea(vector<int> heights) {
    heights.push_back(0);
    vector<int> st;
    int best = 0;
    for (int i = 0; i < (int)heights.size(); i++) {
        while (!st.empty() && heights[st.back()] >= heights[i]) {
            int h = heights[st.back()];
            st.pop_back();
            int left = st.empty() ? 0 : st.back() + 1;
            best = max(best, h * (i - left));
        }
        st.push_back(i);
    }
    return best;
}
```

**相同高度的處理**： 用 `>=` 彈出時，一樣高的柱子中，前面那根的右邊界算短了，但最後一根一樣高的柱子會算出完整的寬度，所以最大值不會錯。

## 2. 矩陣中最大的矩形

### 例題 2：[85. Maximal Rectangle](https://leetcode.com/problems/maximal-rectangle/)

由 `'0'`、`'1'` 組成的矩陣，求只包含 `'1'` 的最大矩形面積。

把每一列當成柱狀圖的「地面」：`heights[c]` = 從這一列往上數，第 `c` 欄連續有幾個 `'1'`。每一列都跑一次 84 題，取最大值。`O(rows × cols)`。

```python
def maximal_rectangle(matrix):
    if not matrix:
        return 0
    heights = [0] * len(matrix[0])
    best = 0
    for row in matrix:
        for c, ch in enumerate(row):
            heights[c] = heights[c] + 1 if ch == '1' else 0
        best = max(best, largest_rectangle_area(heights))
    return best
```

## 3. 對照：最大正方形的 DP 解法

### 例題 3：[221. Maximal Square](https://leetcode.com/problems/maximal-square/)

求只包含 `'1'` 的最大**正方形**面積。正方形比矩形多了「長寬相等」的限制，有更簡單的 DP：

`dp[r][c]` = 以 `(r, c)` 為**右下角**的最大正方形邊長。如果這格是 `'1'`：

```
dp[r][c] = min(dp[r-1][c], dp[r][c-1], dp[r-1][c-1]) + 1
```

三個方向中最短的那個限制了能往外擴多少。

```python
def maximal_square(matrix):
    if not matrix:
        return 0
    rows, cols = len(matrix), len(matrix[0])
    dp = [[0] * (cols + 1) for _ in range(rows + 1)]    # 多一圈 0，省掉邊界判斷
    side = 0
    for r in range(rows):
        for c in range(cols):
            if matrix[r][c] == '1':
                dp[r + 1][c + 1] = min(dp[r][c + 1], dp[r + 1][c], dp[r][c]) + 1
                side = max(side, dp[r + 1][c + 1])
    return side * side
```

（用 85 題的方法也能做：每根柱子的高度與寬度取較小的當邊長。但 DP 更直接。）

## 4. 延伸：以最小值計算貢獻

### 例題 4：[907. Sum of Subarray Minimums](https://leetcode.com/problems/sum-of-subarray-minimums/)

求所有連續子陣列的最小值的總和（對 `10⁹ + 7` 取餘數）。

和 84 題同一個想法：對每個 `arr[i]`，它是多少個子陣列的最小值？往左能延伸 `L` 格、往右能延伸 `R` 格（遇到更小的就停），它就是 `(L + 1) × (R + 1)` 個子陣列的最小值。

**相同的值要避免重複計算**：左邊遇到「嚴格更小」才停、右邊遇到「小於或等於」就停（或反過來），每個子陣列的最小值就只會被算給一個位置。

```python
def sum_subarray_mins(arr):
    MOD = 10**9 + 7
    n = len(arr)
    left = [0] * n                            # 往左延伸的格數（遇到 < 就停）
    right = [0] * n                           # 往右延伸的格數（遇到 <= 就停）
    stack = []
    for i in range(n):
        while stack and arr[stack[-1]] >= arr[i]:
            stack.pop()
        left[i] = i - (stack[-1] if stack else -1) - 1
        stack.append(i)
    stack = []
    for i in range(n - 1, -1, -1):
        while stack and arr[stack[-1]] > arr[i]:
            stack.pop()
        right[i] = (stack[-1] if stack else n) - i - 1
        stack.append(i)
    return sum(arr[i] * (left[i] + 1) * (right[i] + 1) for i in range(n)) % MOD
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 柱狀圖最大矩形 | O(n) | O(n) |
| 矩陣最大矩形（m × n） | O(mn) | O(n) |
| 最大正方形 | O(mn) | O(mn) |
| 最小值貢獻 | O(n) | O(n) |

## 6. 常見錯誤

1. **忘了哨兵**：掃描結束後堆疊裡的柱子沒被結算。
2. **左邊界算錯**：彈出 `j` 後，左邊界是**新的**堆疊頂端加 1；堆疊空了就是 0。
3. **85 題沒有在遇到 `'0'` 時把高度歸零**：高度必須是「連續」的 `'1'`。
4. **907 題兩邊都用同一種比較**：相同的值會被重複計算或漏算。
5. **把 `heights + [0]` 寫成 `heights.append(0)`**：會改到傳進來的陣列。

## 練習

- [84](https://leetcode.com/problems/largest-rectangle-in-histogram/)、[85](https://leetcode.com/problems/maximal-rectangle/)、[221](https://leetcode.com/problems/maximal-square/)、[907](https://leetcode.com/problems/sum-of-subarray-minimums/)（本篇例題）
- [1793. Maximum Score of a Good Subarray](https://leetcode.com/problems/maximum-score-of-a-good-subarray/)：84 題的變形（也可以用雙指標）
- [2104. Sum of Subarray Ranges](https://leetcode.com/problems/sum-of-subarray-ranges/)：907 做兩次（最大值和最小值）
- 技巧課程：[矩形面積](/patterns/rectangle)

下一篇：[06-4 LRU 與 LFU 快取設計](/articles/06/04_lru_lfu_design)。
