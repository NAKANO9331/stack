---
title: 14-4. 編輯距離與雙字串動態規劃
order: 4
description: 最長共同子序列、刪除距離、編輯距離、至多一次編輯的線性判斷，以及萬用字元匹配
tags:
  - 字串
  - 動態規劃
  - 編輯距離
  - LCS
date: '2026-12-06'
draft: false
---

# 編輯距離與雙字串動態規劃

比較兩個字串 `a`（長 m）、`b`（長 n）的題目，幾乎都用同一個框架：

> `dp[i][j]` = 只看 `a` 的前 `i` 個字元和 `b` 的前 `j` 個字元時的答案。

轉移只看最後一個字元 `a[i−1]`、`b[j−1]`：依兩者是否相同分別處理。表格大小 `(m+1) × (n+1)`，多出來的第 0 列 / 第 0 欄代表空字串。

## 1. 最長共同子序列（LCS）

### 例題 1：[1143. Longest Common Subsequence](https://leetcode.com/problems/longest-common-subsequence/)

- `a[i−1] == b[j−1]`：這兩個字元配對，`dp[i][j] = dp[i−1][j−1] + 1`。
- 不同：至少一個用不到，`dp[i][j] = max(dp[i−1][j], dp[i][j−1])`。

```python
def longest_common_subsequence(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]
```

**相同時必須配對的原因**：如果最佳解沒有讓 `a[i−1]` 和 `b[j−1]` 配對，把其中一個原本的配對換成這一對，長度不會變少。

### 例題 2：[583. Delete Operation for Two Strings](https://leetcode.com/problems/delete-operation-for-two-strings/)

只能刪除，最少幾步讓兩個字串相同？保留的部分就是共同子序列，保留越多刪越少：`m + n − 2·LCS`。

```python
def min_distance_delete(a, b):
    return len(a) + len(b) - 2 * longest_common_subsequence(a, b)
```

### 例題 3：[712. Minimum ASCII Delete Sum for Two Strings](https://leetcode.com/problems/minimum-ascii-delete-sum-for-two-strings/)

刪除的成本是字元的 ASCII 值。直接把 DP 改成「最小成本」：

```python
def minimum_delete_sum(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        dp[i][0] = dp[i - 1][0] + ord(a[i - 1])
    for j in range(1, n + 1):
        dp[0][j] = dp[0][j - 1] + ord(b[j - 1])
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = min(dp[i - 1][j] + ord(a[i - 1]), dp[i][j - 1] + ord(b[j - 1]))
    return dp[m][n]
```

## 2. 編輯距離

### 例題 4：[72. Edit Distance](https://leetcode.com/problems/edit-distance/)

把 `a` 變成 `b`，可以插入、刪除、替換一個字元，最少幾次？

<array-viz data-id="edit-distance"></array-viz>

看 `a` 的前 i 個 → `b` 的前 j 個，最後一步只有四種可能：

| 情況 | 來源 | 意義 |
| --- | --- | --- |
| `a[i−1] == b[j−1]` | `dp[i−1][j−1]` | 不用操作 |
| 替換 | `dp[i−1][j−1] + 1` | 把 `a[i−1]` 換成 `b[j−1]` |
| 刪除 | `dp[i−1][j] + 1` | 刪掉 `a[i−1]` |
| 插入 | `dp[i][j−1] + 1` | 在尾端插入 `b[j−1]` |

邊界：`dp[i][0] = i`（全部刪掉）、`dp[0][j] = j`（全部插入）。

```python
def min_distance(a, b):
    m, n = len(a), len(b)
    prev = list(range(n + 1))              # 只保留上一列：O(n) 空間
    for i in range(1, m + 1):
        cur = [i] + [0] * n
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1]
            else:
                cur[j] = 1 + min(prev[j - 1], prev[j], cur[j - 1])
        prev = cur
    return prev[n]
```

```cpp
int minDistance(const string &a, const string &b) {
    int m = a.size(), n = b.size();
    vector<int> prev(n + 1), cur(n + 1);
    iota(prev.begin(), prev.end(), 0);
    for (int i = 1; i <= m; i++) {
        cur[0] = i;
        for (int j = 1; j <= n; j++)
            cur[j] = a[i - 1] == b[j - 1] ? prev[j - 1] : 1 + min({prev[j - 1], prev[j], cur[j - 1]});
        swap(prev, cur);
    }
    return prev[n];
}
```

### 例題 5：[161. One Edit Distance](https://leetcode.com/problems/one-edit-distance/)

兩個字串的編輯距離是不是**恰好** 1？不需要 O(mn) 的 DP：長度差超過 1 必定不是。找到第一個不同的位置後，剩下的部分必須完全相同（依長度決定是替換、刪除還是插入）。

```python
def is_one_edit_distance(s, t):
    if len(s) > len(t):
        s, t = t, s
    if len(t) - len(s) > 1:
        return False
    for i in range(len(s)):
        if s[i] != t[i]:
            if len(s) == len(t):
                return s[i + 1:] == t[i + 1:]     # 替換
            return s[i:] == t[i + 1:]             # 在 s 插入 t[i]
    return len(t) == len(s) + 1                   # 只差最後一個字元
```

## 3. 萬用字元匹配

### 例題 6：[44. Wildcard Matching](https://leetcode.com/problems/wildcard-matching/)

`?` 配一個任意字元，`*` 配任意長度（含空）的字串。`dp[i][j]` = `s` 前 i 個和 `p` 前 j 個能不能完全匹配：

- `p[j−1] == '*'`：`*` 配空（`dp[i][j−1]`），或多匹配 `s` 的一個字元（`dp[i−1][j]`）。
- `p[j−1] == '?'` 或相同字元：`dp[i−1][j−1]`。

```python
def is_match(s, p):
    m, n = len(s), len(p)
    dp = [[False] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = True
    for j in range(1, n + 1):
        dp[0][j] = dp[0][j - 1] and p[j - 1] == '*'
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if p[j - 1] == '*':
                dp[i][j] = dp[i][j - 1] or dp[i - 1][j]
            elif p[j - 1] == '?' or p[j - 1] == s[i - 1]:
                dp[i][j] = dp[i - 1][j - 1]
    return dp[m][n]
```

「`*` 多吃一個字元之後仍然是 `*`」所以來源是 `dp[i−1][j]`（j 不變），這是這題最關鍵的地方。

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 雙字串 DP（長度 m、n） | O(mn) | O(mn)，可壓縮至 O(min(m, n)) |
| 至多一次編輯 | O(m + n) | O(1) |

## 5. 常見錯誤

1. **忘了第 0 列 / 第 0 欄的初始化**（空字串的情況）。
2. **索引差一**：`dp[i][j]` 對應的是 `a[i−1]`、`b[j−1]`。
3. **滾動陣列時覆蓋了還需要的值**：編輯距離需要 `prev[j−1]`，要用兩個陣列，或先存起來。
4. **子序列（LCS）和子字串混淆**：最長共同**子字串**是 `dp[i][j] = dp[i−1][j−1] + 1`、不同時歸 0，答案取最大值。

## 練習

- [1143](https://leetcode.com/problems/longest-common-subsequence/)、[583](https://leetcode.com/problems/delete-operation-for-two-strings/)、[712](https://leetcode.com/problems/minimum-ascii-delete-sum-for-two-strings/)、[72](https://leetcode.com/problems/edit-distance/)、[161](https://leetcode.com/problems/one-edit-distance/)、[44](https://leetcode.com/problems/wildcard-matching/)（本篇例題）
- [10. Regular Expression Matching](https://leetcode.com/problems/regular-expression-matching/)：`*` 作用在前一個字元
- [115. Distinct Subsequences](https://leetcode.com/problems/distinct-subsequences/)：計數版
- 技巧課程：[序列 DP](/patterns/seq-dp)

下一篇：[14-5 KMP 演算法](/articles/14/05_kmp)。
