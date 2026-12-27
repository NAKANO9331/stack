---
title: 10-2. 區間動態規劃
order: 2
description: 狀態為區間 [l, r]，依區間長度由小到大計算；應用於回文子序列、戳氣球、多邊形三角剖分與切棍子
tags:
  - 動態規劃
  - 區間 DP
  - 回文
date: '2026-12-06'
draft: false
---

# 區間動態規劃

區間 DP 的狀態是 `dp[l][r]`：**只看區間 `[l, r]` 這一段時的答案**。轉移有兩種典型形式：

1. **從兩端縮小**：`dp[l][r]` 由 `dp[l + 1][r]`、`dp[l][r − 1]`、`dp[l + 1][r − 1]` 得到（回文類）。
2. **列舉分割點**：`dp[l][r] = 最佳 over k of (dp[l][k] ⊕ dp[k][r] ⊕ 合併成本)`（戳氣球、三角剖分、切棍子）。

**計算順序**：`dp[l][r]` 依賴更短的區間，所以**依長度由小到大**填（或 `l` 從大到小、`r` 從小到大）。時間通常是 `O(n²)`（兩端縮小）或 `O(n³)`（列舉分割點）。

## 1. 由兩端縮小：回文

### 例題 1：[516. Longest Palindromic Subsequence](https://leetcode.com/problems/longest-palindromic-subsequence/)

最長回文**子序列**的長度。`dp[l][r]` = `s[l..r]` 中最長回文子序列的長度：

- `s[l] == s[r]`：兩端可以一起用，`dp[l + 1][r − 1] + 2`。
- 否則至少捨棄一端：`max(dp[l + 1][r], dp[l][r − 1])`。

```python
def longest_palindrome_subseq(s):
    n = len(s)
    dp = [[0] * n for _ in range(n)]
    for l in range(n - 1, -1, -1):           # l 從大到小
        dp[l][l] = 1
        for r in range(l + 1, n):            # r 從小到大
            if s[l] == s[r]:
                dp[l][r] = dp[l + 1][r - 1] + 2
            else:
                dp[l][r] = max(dp[l + 1][r], dp[l][r - 1])
    return dp[0][n - 1]
```

（`l + 1 > r − 1` 時，`dp[l + 1][r − 1]` 是還沒填的 0，恰好代表空區間。）

C++ 版本：

```cpp
int longestPalindromeSubseq(const string& s) {
    int n = s.size();
    vector<vector<int>> dp(n, vector<int>(n, 0));
    for (int l = n - 1; l >= 0; l--) {
        dp[l][l] = 1;
        for (int r = l + 1; r < n; r++)
            dp[l][r] = s[l] == s[r] ? dp[l + 1][r - 1] + 2 : max(dp[l + 1][r], dp[l][r - 1]);
    }
    return dp[0][n - 1];
}
```

### 例題 2：[647. Palindromic Substrings](https://leetcode.com/problems/palindromic-substrings/) 與 [5. Longest Palindromic Substring](https://leetcode.com/problems/longest-palindromic-substring/)

回文**子字串**（連續）。`is_pal[l][r]` = `s[l..r]` 是不是回文：兩端相同，而且裡面也是回文（長度 ≤ 2 時裡面是空的）。

```python
def palindrome_table(s):
    n = len(s)
    is_pal = [[False] * n for _ in range(n)]
    for l in range(n - 1, -1, -1):
        for r in range(l, n):
            is_pal[l][r] = s[l] == s[r] and (r - l <= 2 or is_pal[l + 1][r - 1])
    return is_pal


def count_substrings(s):
    t = palindrome_table(s)
    return sum(t[l][r] for l in range(len(s)) for r in range(l, len(s)))


def longest_palindrome(s):
    t = palindrome_table(s)
    best = (0, 0)
    for l in range(len(s)):
        for r in range(l, len(s)):
            if t[l][r] and r - l > best[1] - best[0]:
                best = (l, r)
    return s[best[0]:best[1] + 1]
```

這兩題也可以用「中心擴展」做到 `O(1)` 空間，或用 Manacher 做到 `O(n)`（見[字串章](/articles/14/02_palindrome)）。

## 2. 列舉分割點

### 例題 3：[312. Burst Balloons](https://leetcode.com/problems/burst-balloons/)

戳破第 `i` 顆氣球得到 `nums[i − 1] × nums[i] × nums[i + 1]` 枚硬幣（左右是**目前**還在的相鄰氣球，邊界外當成 1），求最多能得到多少。

直接想「先戳哪一顆」很難，因為戳完之後鄰居會改變。**反過來想「最後戳哪一顆」**：在兩端各加一顆值為 1 的虛擬氣球，`dp[l][r]` = 戳破**開區間** `(l, r)` 裡所有氣球的最大收益。如果 `k` 是這段裡**最後**被戳破的，那時它的左右鄰居必定是 `l` 和 `r`：

```
dp[l][r] = max over l < k < r of ( dp[l][k] + dp[k][r] + a[l] × a[k] × a[r] )
```

```python
def max_coins(nums):
    a = [1] + nums + [1]
    n = len(a)
    dp = [[0] * n for _ in range(n)]
    for length in range(2, n):               # r − l 由小到大
        for l in range(0, n - length):
            r = l + length
            dp[l][r] = max(dp[l][k] + dp[k][r] + a[l] * a[k] * a[r] for k in range(l + 1, r))
    return dp[0][n - 1]
```

「**最後一步做什麼**」讓左右兩邊變成互不影響的子問題，是區間 DP 的關鍵思考方式。

### 例題 4：[1039. Minimum Score Triangulation of Polygon](https://leetcode.com/problems/minimum-score-triangulation-of-polygon/)

凸多邊形的頂點值依序是 `values`，把它切成三角形，每個三角形的分數是三個頂點值的乘積，求總分數最小值。

邊 `(l, r)` 必定屬於某個三角形，第三個頂點 `k` 在 `l` 和 `r` 之間；這個三角形把多邊形切成 `[l, k]` 和 `[k, r]` 兩塊。

```python
def min_score_triangulation(values):
    n = len(values)
    dp = [[0] * n for _ in range(n)]
    for length in range(2, n):
        for l in range(0, n - length):
            r = l + length
            dp[l][r] = min(dp[l][k] + dp[k][r] + values[l] * values[k] * values[r] for k in range(l + 1, r))
    return dp[0][n - 1]
```

和戳氣球的程式幾乎一模一樣——兩題的結構相同。

### 例題 5：[1547. Minimum Cost to Cut a Stick](https://leetcode.com/problems/minimum-cost-to-cut-a-stick/)

長度 `n` 的棍子，要在 `cuts` 的位置各切一刀，每一刀的成本是**當下那一段的長度**，順序自己決定，求最小總成本。

把 `0` 和 `n` 加進切點並排序，`dp[i][j]` = 把切點 `i` 到切點 `j` 之間這一段切完的最小成本。第一刀切在中間某個 `k`，成本是這段的長度 `c[j] − c[i]`。

```python
def min_cost_cut(n, cuts):
    c = [0] + sorted(cuts) + [n]
    m = len(c)
    dp = [[0] * m for _ in range(m)]
    for length in range(2, m):
        for i in range(0, m - length):
            j = i + length
            dp[i][j] = c[j] - c[i] + min(dp[i][k] + dp[k][j] for k in range(i + 1, j))
    return dp[0][m - 1]
```

## 3. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 由兩端縮小 | O(n²) | O(n²) |
| 列舉分割點 | O(n³) | O(n²) |

## 4. 常見錯誤

1. **按 `l` 從小到大填**：`dp[l][r]` 需要 `dp[l + 1][...]`，那時還沒算。要 `l` 從大到小，或按長度。
2. **戳氣球想「先戳誰」**：鄰居會變，子問題不獨立。要想「最後戳誰」。
3. **開區間、閉區間混用**：戳氣球的 `(l, r)` 是開區間，`l`、`r` 本身不戳。
4. **回文子字串的長度 ≤ 2 沒特別處理**：`dp[l + 1][r − 1]` 會變成 `l + 1 > r − 1` 的無效區間。
5. **長度迴圈的範圍差一**：用 `r = l + length`，確認 `r` 不超過最後一個索引。

## 練習

- [516](https://leetcode.com/problems/longest-palindromic-subsequence/)、[647](https://leetcode.com/problems/palindromic-substrings/)、[5](https://leetcode.com/problems/longest-palindromic-substring/)、[312](https://leetcode.com/problems/burst-balloons/)、[1039](https://leetcode.com/problems/minimum-score-triangulation-of-polygon/)、[1547](https://leetcode.com/problems/minimum-cost-to-cut-a-stick/)（本篇例題）
- [1312. Minimum Insertion Steps to Make a String Palindrome](https://leetcode.com/problems/minimum-insertion-steps-to-make-a-string-palindrome/)：長度 − 最長回文子序列
- [664. Strange Printer](https://leetcode.com/problems/strange-printer/)：分割點 DP 的進階題

下一篇：[10-3 0-1 背包](/articles/10/03_knapsack_01)。
