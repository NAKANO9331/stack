---
title: 14-3. 後綴陣列與 LCP (*)
order: 3
description: 以倍增法建立後綴陣列、以 Kasai 演算法計算 LCP，並用於最長重複子字串、不同子字串個數與最長共同子字串
tags:
  - 字串
  - 後綴陣列
  - LCP
  - 後綴樹
date: '2026-12-06'
draft: false
---

# 後綴陣列與 LCP (*)

**每個子字串都是某個後綴的前綴。** 把所有後綴排序之後，「相同的子字串」會集中在相鄰的後綴上——這讓許多「所有子字串」的問題變成一次線性掃描。

<array-viz data-id="suffix-array"></array-viz>

- **後綴陣列** `sa`：`sa[k]` 是第 k 小的後綴的起點。
- **rank**：`rank[i]` 是後綴 `i` 排第幾，`rank[sa[k]] = k`。
- **LCP 陣列**：`lcp[k]` 是 `sa[k]` 和 `sa[k − 1]` 兩個後綴的最長共同前綴長度。

## 1. 建立後綴陣列

### 直接排序

```python
def suffix_array_naive(s):
    return sorted(range(len(s)), key=lambda i: s[i:])
```

比較兩個後綴最多 O(n)，總共 O(n² log n)，而且切片會用 O(n²) 記憶體。n ≤ 幾千可以用。

### 倍增法 O(n log² n)

想法：先按**前 1 個字元**排序，再按前 2 個、前 4 個……。知道每個後綴「前 k 個字元」的排名之後，「前 2k 個字元」就是一對 `(rank[i], rank[i + k])`，排序這些數對即可。後綴長度不足時，`rank[i + k]` 當作 −1（比任何字元都小）。

```python
def suffix_array(s):
    n = len(s)
    if n == 0:
        return []
    rank = [ord(c) for c in s]
    sa = list(range(n))
    k = 1
    while True:
        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)  # noqa: E731
        sa.sort(key=key)
        new_rank = [0] * n
        for t in range(1, n):
            new_rank[sa[t]] = new_rank[sa[t - 1]] + (key(sa[t]) != key(sa[t - 1]))
        rank = new_rank
        if rank[sa[-1]] == n - 1:        # 所有排名都不同，排序完成
            break
        k *= 2
    return sa
```

```cpp
vector<int> suffixArray(const string &s) {
    int n = s.size();
    vector<int> sa(n), rk(n), tmp(n);
    for (int i = 0; i < n; i++) sa[i] = i, rk[i] = (unsigned char)s[i];
    for (int k = 1; n > 1; k *= 2) {
        auto key = [&](int i) { return make_pair(rk[i], i + k < n ? rk[i + k] : -1); };
        sort(sa.begin(), sa.end(), [&](int a, int b) { return key(a) < key(b); });
        tmp[sa[0]] = 0;
        for (int t = 1; t < n; t++) tmp[sa[t]] = tmp[sa[t - 1]] + (key(sa[t - 1]) < key(sa[t]));
        rk = tmp;
        if (rk[sa[n - 1]] == n - 1) break;
    }
    return sa;
}
```

每一輪排序 O(n log n)，最多 log n 輪。用基數排序可以降到 O(n log n)；競賽還有 O(n) 的 SA-IS，面試不需要。

## 2. Kasai 演算法：O(n) 求 LCP

直接比較相鄰後綴是 O(n²)。Kasai 的觀察：**按原字串的順序**處理後綴 `i = 0, 1, 2, …`，如果後綴 `i` 和它在 sa 裡的前一個有長度 `h` 的共同前綴，那後綴 `i + 1` 至少有 `h − 1`（兩邊都去掉第一個字元，順序不變）。所以 `h` 每次最多減 1，總共只會增加 O(n) 次。

```python
def lcp_array(s, sa):
    """lcp[k] = sa[k] 與 sa[k-1] 的最長共同前綴；lcp[0] = 0。"""
    n = len(s)
    rank = [0] * n
    for k, i in enumerate(sa):
        rank[i] = k
    lcp = [0] * n
    h = 0
    for i in range(n):
        if rank[i] == 0:
            h = 0
            continue
        j = sa[rank[i] - 1]
        while i + h < n and j + h < n and s[i + h] == s[j + h]:
            h += 1
        lcp[rank[i]] = h
        if h:
            h -= 1
    return lcp
```

## 3. 應用

### 最長重複子字串：[1044. Longest Duplicate Substring](https://leetcode.com/problems/longest-duplicate-substring/)

出現至少兩次的最長子字串。兩個相同的子字串是兩個後綴的共同前綴，而任兩個後綴的 LCP ≤ 排序後介於它們之間的相鄰 LCP，所以答案就是**最大的 lcp**。

```python
def longest_dup_substring(s):
    if not s:
        return ''
    sa = suffix_array(s)
    lcp = lcp_array(s, sa)
    k = max(range(len(s)), key=lambda t: lcp[t])
    return s[sa[k]:sa[k] + lcp[k]]
```

（n = 3×10⁴ 時 Python 的倍增法可能偏慢，這題也常用[字串雜湊 + 二分搜尋](/articles/14/10_string_hashing)。）

### 不同子字串的個數

每個後綴 `sa[k]` 貢獻 `n − sa[k]` 個前綴，其中前 `lcp[k]` 個已經在前一個後綴出現過：

```
不同子字串數 = Σ (n − sa[k] − lcp[k]) = n(n + 1)/2 − Σ lcp
```

```python
def count_distinct_substrings(s):
    n = len(s)
    lcp = lcp_array(s, suffix_array(s))
    return n * (n + 1) // 2 - sum(lcp)
```

### 兩個字串的最長共同子字串

把 `a + '#' + b` 建後綴陣列（`#` 不出現在兩個字串裡）。共同子字串是「一個來自 a、一個來自 b 的後綴」的共同前綴，答案是**相鄰且分屬兩邊**的後綴中最大的 lcp。

```python
def longest_common_substring(a, b):
    s = a + '\x01' + b
    sa = suffix_array(s)
    lcp = lcp_array(s, sa)
    n_a = len(a)
    best, pos = 0, 0
    for k in range(1, len(s)):
        if (sa[k] < n_a) != (sa[k - 1] < n_a) and lcp[k] > best:
            best, pos = lcp[k], sa[k]
    return s[pos:pos + best]
```

分隔字元保證共同前綴不會跨過 `a` 的結尾。（[718. Maximum Length of Repeated Subarray](https://leetcode.com/problems/maximum-length-of-repeated-subarray/) 是同一個問題的陣列版，n ≤ 1000 用 DP 即可。）

## 4. 後綴樹（概念）

把所有後綴插入一棵 [Trie](/articles/11/05_trie)，再把只有一個孩子的鏈壓縮成一條邊，就是**後綴樹**：O(n) 個節點，可以用 Ukkonen 演算法 O(n) 建出。

- 後綴陣列 = 後綴樹的葉節點按字典序排列。
- LCP = 相鄰葉節點的最低共同祖先的深度。

後綴樹功能更強，但實作非常複雜；後綴陣列 + LCP 能解決幾乎所有相同的問題，記憶體也小得多。面試只需要知道概念。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 直接排序 | O(n² log n) | O(n²) |
| 倍增法 | O(n log² n) | O(n) |
| Kasai 演算法 | O(n) | O(n) |
| 最長重複子字串、不同子字串個數 | O(n)（已有 LCP） | O(1) |

## 6. 常見錯誤

1. **倍增法的第二關鍵字**：後綴長度不夠時要當作最小（−1）。
2. **Kasai 在 `rank[i] == 0` 時要把 h 歸零**。
3. **兩字串合併時的分隔字元**要選不會出現的字元。
4. **以為最長重複子字串要看所有後綴對**：只要看相鄰的。

## 練習

- [1044](https://leetcode.com/problems/longest-duplicate-substring/)（本篇例題）
- [1698. Number of Distinct Substrings in a String](https://leetcode.com/problems/number-of-distinct-substrings-in-a-string/)
- 對照測試：隨機字串，比較 `suffix_array` 和直接排序的結果

下一篇：[14-4 編輯距離與雙字串動態規劃](/articles/14/04_edit_distance)。
