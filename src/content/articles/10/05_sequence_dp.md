---
title: 10-5. 序列動態規劃
order: 5
description: 以兩個序列的前綴為狀態，應用於最長共同子序列、編輯距離、刪除操作、不同的子序列與交錯字串
tags:
  - 動態規劃
  - 序列 DP
  - LCS
  - 編輯距離
date: '2026-12-06'
draft: false
---

# 序列動態規劃

處理**兩個序列**時，狀態通常定義為：

> `dp[i][j]` = 只看 `a` 的前 `i` 個字元和 `b` 的前 `j` 個字元時的答案。

轉移的思考方式：**看兩個前綴的最後一個字元** `a[i − 1]` 和 `b[j − 1]`，它們相同或不同時各有哪些選擇。表格額外保留一列與一欄代表空字串，以簡化邊界處理。

## 1. 最長共同子序列

### 例題 1：[1143. Longest Common Subsequence](https://leetcode.com/problems/longest-common-subsequence/)

兩個字串最長的共同**子序列**（可以不連續，順序要一致）的長度。

- 最後一個字元相同：它必定可以放進 LCS，`dp[i][j] = dp[i − 1][j − 1] + 1`。
- 不同：至少有一個不在 LCS 裡，`dp[i][j] = max(dp[i − 1][j], dp[i][j − 1])`。

<array-viz data-id="dp-lcs"></array-viz>

```python
def longest_common_subsequence(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[n][m]
```

C++ 版本：

```cpp
int longestCommonSubsequence(const string& a, const string& b) {
    int n = a.size(), m = b.size();
    vector<vector<int>> dp(n + 1, vector<int>(m + 1, 0));
    for (int i = 1; i <= n; i++)
        for (int j = 1; j <= m; j++)
            dp[i][j] = a[i - 1] == b[j - 1] ? dp[i - 1][j - 1] + 1 : max(dp[i - 1][j], dp[i][j - 1]);
    return dp[n][m];
}
```

**字元相同時可以直接配對的原因**：假設最佳答案沒有把 `a[i − 1]` 和 `b[j − 1]` 配對。如果其中一個沒被用到，換成它們配對不會更差；如果兩個都被用到但配給別人，交叉配對不合法。所以讓它們配對必定不吃虧。

### 例題 2：[1035. Uncrossed Lines](https://leetcode.com/problems/uncrossed-lines/)

兩排數字，相同的數字之間可以連線，線不能交叉，最多連幾條？「不交叉」就是「順序一致」——這就是 LCS。

```python
def max_uncrossed_lines(nums1, nums2):
    return longest_common_subsequence(nums1, nums2)
```

## 2. 編輯距離

### 例題 3：[72. Edit Distance](https://leetcode.com/problems/edit-distance/)

把 `a` 變成 `b`，每次可以插入、刪除或替換一個字元，最少要幾步？

`dp[i][j]` = 把 `a` 的前 `i` 個變成 `b` 的前 `j` 個的最少步數：

- 最後字元相同：不用動它，`dp[i − 1][j − 1]`。
- 不同：三種操作取最小，再加 1——
  - 替換 `a[i − 1]` 成 `b[j − 1]`：`dp[i − 1][j − 1]`。
  - 刪除 `a[i − 1]`：`dp[i − 1][j]`。
  - 插入 `b[j − 1]`：`dp[i][j − 1]`。
- 邊界：`dp[i][0] = i`（刪光），`dp[0][j] = j`（全部插入）。

```python
def min_distance(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1])
    return dp[n][m]
```

### 例題 4：[583. Delete Operation for Two Strings](https://leetcode.com/problems/delete-operation-for-two-strings/)

只能刪除，最少刪幾個字元讓兩個字串相同？保留的部分就是共同子序列，留得越長刪得越少：答案是 `len(a) + len(b) − 2 × LCS`。

```python
def min_delete_distance(a, b):
    return len(a) + len(b) - 2 * longest_common_subsequence(a, b)
```

## 3. 計數

### 例題 5：[115. Distinct Subsequences](https://leetcode.com/problems/distinct-subsequences/)

`s` 有幾個**不同位置**的子序列等於 `t`？

`dp[i][j]` = `s` 的前 `i` 個字元中，等於 `t` 的前 `j` 個字元的子序列數：

- 不用 `s[i − 1]`：`dp[i − 1][j]`。
- 用 `s[i − 1]` 配 `t[j − 1]`（要相同）：`dp[i − 1][j − 1]`。
- 邊界：`dp[i][0] = 1`（空的 `t` 只有一種方法：不選取任何字元）。

```python
def num_distinct(s, t):
    n, m = len(s), len(t)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = 1
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            dp[i][j] = dp[i - 1][j]
            if s[i - 1] == t[j - 1]:
                dp[i][j] += dp[i - 1][j - 1]
    return dp[n][m]
```

## 4. 判斷

### 例題 6：[97. Interleaving String](https://leetcode.com/problems/interleaving-string/)

`s3` 能不能由 `s1` 和 `s2` 交錯組成（各自保持順序）？

`dp[i][j]` = `s1` 的前 `i` 個和 `s2` 的前 `j` 個能不能交錯出 `s3` 的前 `i + j` 個。`s3` 的最後一個字元要嘛來自 `s1[i − 1]`，要嘛來自 `s2[j − 1]`。

```python
def is_interleave(s1, s2, s3):
    n, m = len(s1), len(s2)
    if n + m != len(s3):
        return False
    dp = [[False] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = True
    for i in range(n + 1):
        for j in range(m + 1):
            if i and s1[i - 1] == s3[i + j - 1] and dp[i - 1][j]:
                dp[i][j] = True
            if j and s2[j - 1] == s3[i + j - 1] and dp[i][j - 1]:
                dp[i][j] = True
    return dp[n][m]
```

## 5. 空間最佳化

這些表格的每一列只依賴上一列（和同一列左邊），可以只留兩列，或一列加一個變數存「左上角」。以 LCS 為例：

```python
def lcs_one_row(a, b):
    dp = [0] * (len(b) + 1)
    for ch in a:
        diag = 0                             # dp[i − 1][j − 1]
        for j in range(1, len(b) + 1):
            above = dp[j]                    # dp[i − 1][j]
            dp[j] = diag + 1 if ch == b[j - 1] else max(above, dp[j - 1])
            diag = above
    return dp[-1]
```

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 所有例題（長度 m、n） | O(mn) | O(mn)，可壓縮至 O(min(m, n)) |

## 7. 常見錯誤

1. **索引差一**：`dp[i][j]` 對應的字元是 `a[i − 1]`、`b[j − 1]`。
2. **邊界初始值**：編輯距離的第 0 列、第 0 欄不是 0；子序列計數的 `dp[i][0]` 是 1。
3. **子序列與子字串混淆**：最長共同**子字串**（連續）的轉移是「相同時 `+1`，不同時歸零」，答案取整張表的最大值。
4. **空間最佳化時覆蓋了左上角**：要先用變數存起來。
5. **97 題沒先檢查長度**：長度不合直接回傳 False。

## 練習

- [1143](https://leetcode.com/problems/longest-common-subsequence/)、[1035](https://leetcode.com/problems/uncrossed-lines/)、[72](https://leetcode.com/problems/edit-distance/)、[583](https://leetcode.com/problems/delete-operation-for-two-strings/)、[115](https://leetcode.com/problems/distinct-subsequences/)、[97](https://leetcode.com/problems/interleaving-string/)（本篇例題）
- [718. Maximum Length of Repeated Subarray](https://leetcode.com/problems/maximum-length-of-repeated-subarray/)：最長共同子字串
- [10. Regular Expression Matching](https://leetcode.com/problems/regular-expression-matching/)：同樣的表格，轉移多了 `*` 的情況
- 技巧課程：[序列 DP](/patterns/seq-dp)

下一篇：[10-6 網格動態規劃](/articles/10/06_grid_matrix_dp)。
