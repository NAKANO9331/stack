---
title: 14-2. 回文：判定、中心擴展與回文 DP
order: 2
description: 雙指標判定回文（含跳過非字母、最多刪一個字元）、中心擴展找最長回文子字串與數回文子字串、區間 DP 求最長回文子序列，以及回文分割的預處理表
tags:
  - 字串
  - 回文
  - 雙指標
  - 動態規劃
date: '2026-12-06'
draft: false
---

# 回文：判定、中心擴展與回文 DP

**回文**：正讀反讀都一樣。三種常見問題：

| 問題 | 方法 | 時間 |
| --- | --- | --- |
| 這個字串是不是回文 | 左右雙指標 | O(n) |
| 最長回文**子字串**（連續）、回文子字串個數 | 中心擴展 | O(n²)，Manacher O(n) |
| 最長回文**子序列**（不連續） | 區間 DP | O(n²) |

## 1. 判定

### 例題 1：[125. Valid Palindrome](https://leetcode.com/problems/valid-palindrome/)

只看字母和數字、忽略大小寫。左右指標各自跳過不算的字元再比較。

```python
def is_palindrome(s):
    i, j = 0, len(s) - 1
    while i < j:
        if not s[i].isalnum():
            i += 1
        elif not s[j].isalnum():
            j -= 1
        else:
            if s[i].lower() != s[j].lower():
                return False
            i += 1
            j -= 1
    return True
```

### 例題 2：[680. Valid Palindrome II](https://leetcode.com/problems/valid-palindrome-ii/)

最多刪掉一個字元，能不能變成回文？左右比到第一個不同的位置時，只有兩種選擇：刪左邊或刪右邊，剩下的部分必須是回文。

```python
def valid_palindrome(s):
    def is_pal(i, j):
        while i < j:
            if s[i] != s[j]:
                return False
            i += 1
            j -= 1
        return True

    i, j = 0, len(s) - 1
    while i < j:
        if s[i] != s[j]:
            return is_pal(i + 1, j) or is_pal(i, j - 1)
        i += 1
        j -= 1
    return True
```

## 2. 中心擴展

每個回文都有一個**中心**：長度奇數時是一個字元，偶數時是兩個字元之間。長度 n 的字串有 `2n − 1` 個中心。從每個中心往兩邊擴展，直到兩邊不同。

```
  a b a c a b a
        ↑ 中心 c：擴展到 abacaba
```

```python
def expand(s, lo, hi):
    """從 [lo, hi] 往外擴展，回傳最長回文的 (左, 右)（含）。"""
    while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
        lo -= 1
        hi += 1
    return lo + 1, hi - 1
```

### 例題 3：[5. Longest Palindromic Substring](https://leetcode.com/problems/longest-palindromic-substring/)

```python
def longest_palindrome(s):
    best = (0, 0)
    for c in range(len(s)):
        for lo, hi in (expand(s, c, c), expand(s, c, c + 1)):   # 奇數、偶數長度
            if hi - lo > best[1] - best[0]:
                best = (lo, hi)
    return s[best[0]:best[1] + 1] if s else ''
```

```cpp
string longestPalindrome(const string &s) {
    int n = s.size(), bestL = 0, bestLen = n ? 1 : 0;
    for (int c = 0; c < n; c++) {
        for (int odd = 0; odd < 2; odd++) {
            int lo = c, hi = c + odd;           // odd = 0：奇數長度；odd = 1：偶數長度
            while (lo >= 0 && hi < n && s[lo] == s[hi]) lo--, hi++;
            if (hi - lo - 1 > bestLen) bestLen = hi - lo - 1, bestL = lo + 1;
        }
    }
    return s.substr(bestL, bestLen);
}
```

O(n²) 時間、O(1) 空間。要 O(n) 見 [Manacher](/articles/14/09_manacher)。

### 例題 4：[647. Palindromic Substrings](https://leetcode.com/problems/palindromic-substrings/)

回文子字串有幾個？每個中心擴展時，**每多擴展一層就多一個回文**。

```python
def count_substrings(s):
    count = 0
    for c in range(2 * len(s) - 1):
        lo, hi = c // 2, c // 2 + c % 2       # c 為偶數：單一字元中心；奇數：兩字元之間
        while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
            count += 1
            lo -= 1
            hi += 1
    return count
```

## 3. 回文子序列：區間 DP

### 例題 5：[516. Longest Palindromic Subsequence](https://leetcode.com/problems/longest-palindromic-subsequence/)

子序列可以跳著選。`dp[i][j]` = `s[i..j]` 中最長回文子序列的長度：

- `s[i] == s[j]`：兩端都選，`dp[i][j] = dp[i+1][j-1] + 2`。
- 否則至少丟掉一端：`dp[i][j] = max(dp[i+1][j], dp[i][j-1])`。

`dp[i][j]` 依賴 `i + 1`，所以 `i` 從大到小算。這是[區間 DP](/articles/10/02_interval_dp) 的典型。

```python
def longest_palindrome_subseq(s):
    n = len(s)
    dp = [[0] * n for _ in range(n)]
    for i in range(n - 1, -1, -1):
        dp[i][i] = 1
        for j in range(i + 1, n):
            if s[i] == s[j]:
                dp[i][j] = dp[i + 1][j - 1] + 2
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])
    return dp[0][n - 1] if n else 0
```

另一個看法：最長回文子序列 = `s` 和 `reversed(s)` 的[最長共同子序列](/articles/14/04_edit_distance)。

### 例題 6：[1312. Minimum Insertion Steps to Make a String Palindrome](https://leetcode.com/problems/minimum-insertion-steps-to-make-a-string-palindrome/)

最少插入幾個字元變成回文？不在最長回文子序列裡的字元，每個都需要插入一個配對：答案 `n − LPS`。

```python
def min_insertions(s):
    return len(s) - longest_palindrome_subseq(s)
```

## 4. 回文分割

### 例題 7：[131. Palindrome Partitioning](https://leetcode.com/problems/palindrome-partitioning/)

列出所有把字串切成「每段都是回文」的方法。先用 DP 算好 `is_pal[i][j]`（O(n²)），回溯時 O(1) 判斷。

```python
def partition(s):
    n = len(s)
    is_pal = [[False] * n for _ in range(n)]
    for i in range(n - 1, -1, -1):
        for j in range(i, n):
            is_pal[i][j] = s[i] == s[j] and (j - i < 2 or is_pal[i + 1][j - 1])
    out, path = [], []

    def dfs(start):
        if start == n:
            out.append(path[:])
            return
        for end in range(start, n):
            if is_pal[start][end]:
                path.append(s[start:end + 1])
                dfs(end + 1)
                path.pop()
    dfs(0)
    return out
```

### 例題 8：[132. Palindrome Partitioning II](https://leetcode.com/problems/palindrome-partitioning-ii/)

最少切幾刀？`cuts[j]` = `s[0..j]` 的最少刀數，`= min(cuts[i − 1] + 1)`，其中 `s[i..j]` 是回文（`i = 0` 時不用切）。

```python
def min_cut(s):
    n = len(s)
    is_pal = [[False] * n for _ in range(n)]
    for i in range(n - 1, -1, -1):
        for j in range(i, n):
            is_pal[i][j] = s[i] == s[j] and (j - i < 2 or is_pal[i + 1][j - 1])
    cuts = [0] * n
    for j in range(n):
        if is_pal[0][j]:
            cuts[j] = 0
        else:
            cuts[j] = min(cuts[i - 1] + 1 for i in range(1, j + 1) if is_pal[i][j])
    return cuts[-1]
```

## 5. 常見錯誤

1. **只處理奇數長度的中心**：`"abba"` 的中心在兩個 b 之間。
2. **子字串和子序列搞混**：子字串用中心擴展，子序列用 DP。
3. **區間 DP 的計算順序**：`dp[i][j]` 依賴 `dp[i+1][...]`，`i` 要倒著算。
4. **回文分割每次都重新判斷回文**：先建表。

## 練習

- [125](https://leetcode.com/problems/valid-palindrome/)、[680](https://leetcode.com/problems/valid-palindrome-ii/)、[5](https://leetcode.com/problems/longest-palindromic-substring/)、[647](https://leetcode.com/problems/palindromic-substrings/)、[516](https://leetcode.com/problems/longest-palindromic-subsequence/)、[1312](https://leetcode.com/problems/minimum-insertion-steps-to-make-a-string-palindrome/)、[131](https://leetcode.com/problems/palindrome-partitioning/)、[132](https://leetcode.com/problems/palindrome-partitioning-ii/)（本篇例題）
- [409. Longest Palindrome](https://leetcode.com/problems/longest-palindrome/)：用字元重組回文，數成對的個數
- [214. Shortest Palindrome](https://leetcode.com/problems/shortest-palindrome/)：見 [KMP](/articles/14/05_kmp)
- 技巧課程：[回文・中心擴展](/patterns/str-palindrome)

下一篇：[14-3 後綴陣列](/articles/14/03_suffix_tree)。
