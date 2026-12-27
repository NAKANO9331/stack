---
title: 14-9. Manacher 演算法 (*)
order: 9
description: 利用已知回文的對稱性，在 O(n) 內求出每個中心的最長回文半徑
tags:
  - 字串
  - Manacher
  - 回文
date: '2026-12-06'
draft: false
---

# Manacher 演算法 (*)

[中心擴展](/articles/14/02_palindrome)對每個中心都從半徑 0 開始擴展，最壞 O(n²)（例如 `"aaaa…a"`）。Manacher 的想法和 [Z 函數](/articles/14/08_z_function)一樣：**利用已經知道的資訊，跳過不必要的比較**。

## 1. 以分隔字元統一奇偶長度

`"abba"` 的中心在兩個 b 之間。在每個字元之間（和頭尾）插入 `#`：

```
a b b a  →  # a # b # b # a #
```

現在**每個回文都以某個位置為中心、長度是奇數**。設 `d[i]` 是新字串中以 `i` 為中心的回文半徑（不含中心），那對應原字串的回文長度恰好就是 `d[i]`。

## 2. 利用對稱性

維護目前**右端最遠**的回文：中心 `C`、右界 `R = C + d[C]`。處理 `i`（`i > C`）時，它關於 `C` 的鏡像是 `mirror = 2C − i`。

- 如果 `i < R`：在 `[2C − R, R]` 這個大回文裡，`i` 周圍和 `mirror` 周圍是對稱的，所以 `d[i] ≥ min(R − i, d[mirror])`。超過 `R` 的部分不知道，再繼續擴展。
- 如果 `i ≥ R`：從 0 開始擴展。

<array-viz data-id="manacher"></array-viz>

```python
def manacher(s):
    """回傳 d：在 '#' 插入後的字串上，以每個位置為中心的回文半徑。"""
    t = '#' + '#'.join(s) + '#'
    n = len(t)
    d = [0] * n
    c = r = 0
    for i in range(n):
        if i < r:
            d[i] = min(r - i, d[2 * c - i])
        while i - d[i] - 1 >= 0 and i + d[i] + 1 < n and t[i - d[i] - 1] == t[i + d[i] + 1]:
            d[i] += 1
        if i + d[i] > r:
            c, r = i, i + d[i]
    return d
```

```cpp
vector<int> manacher(const string &s) {
    string t = "#";
    for (char ch : s) t += ch, t += '#';
    int n = t.size();
    vector<int> d(n);
    for (int i = 0, c = 0, r = 0; i < n; i++) {
        if (i < r) d[i] = min(r - i, d[2 * c - i]);
        while (i - d[i] - 1 >= 0 && i + d[i] + 1 < n && t[i - d[i] - 1] == t[i + d[i] + 1]) d[i]++;
        if (i + d[i] > r) c = i, r = i + d[i];
    }
    return d;
}
```

**O(n) 的證明**：和 Z 函數相同：`while` 每成功擴展一次，`r` 就右移一格，`r` 最多到 `2n + 1`。

## 3. 應用

### 例題 1：[5. Longest Palindromic Substring](https://leetcode.com/problems/longest-palindromic-substring/)

找最大的 `d[i]`。在新字串中的回文是 `t[i − d : i + d + 1]`，對應原字串的起點是 `(i − d) // 2`，長度是 `d`。

```python
def longest_palindrome_manacher(s):
    if not s:
        return ''
    d = manacher(s)
    i = max(range(len(d)), key=lambda k: d[k])
    start = (i - d[i]) // 2
    return s[start:start + d[i]]
```

### 例題 2：[647. Palindromic Substrings](https://leetcode.com/problems/palindromic-substrings/)

以 `i` 為中心的回文子字串（原字串中）有 `(d[i] + 1) // 2` 個：`#` 位置的中心對應偶數長度，字元位置的中心對應奇數長度，每個中心的回文長度每次增加 2。

```python
def count_palindromes_manacher(s):
    return sum((x + 1) // 2 for x in manacher(s))
```

### 例題 3：判斷任意子字串是不是回文

`s[l..r]`（含）的中心在新字串的 `l + r + 1`，它是回文 ⇔ `d[l + r + 1] ≥ r − l + 1`。O(n) 前處理後每次 O(1)。

```python
def palindrome_checker(s):
    d = manacher(s)

    def is_pal(l, r):
        return d[l + r + 1] >= r - l + 1
    return is_pal
```

這可以取代[回文分割](/articles/14/02_palindrome)中 O(n²) 的 `is_pal` 表。

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 所有中心的回文半徑 | O(n) | O(n) |

## 5. 常見錯誤

1. **鏡像位置算錯**：`2C − i`。
2. **借用時沒取 `min(R − i, …)`**。
3. **新字串和原字串的索引換算**：起點 `(i − d) // 2`、長度 `d`。
4. **用 `#` 但原字串也有 `#`**：不影響正確性（`#` 只和 `#` 比較位置對齊），但為了清楚可以改用不會出現的字元。

## 練習

- [5](https://leetcode.com/problems/longest-palindromic-substring/)、[647](https://leetcode.com/problems/palindromic-substrings/)（本篇例題）
- [1960. Maximum Product of the Length of Two Palindromic Substrings](https://leetcode.com/problems/maximum-product-of-the-length-of-two-palindromic-substrings/)：Manacher + 前後綴最大值
- 技巧課程：[回文・中心擴展](/patterns/str-palindrome)

下一篇：[14-10 字串雜湊](/articles/14/10_string_hashing)。
