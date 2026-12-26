---
title: 14-7. Boyer-Moore：從右往左比、一次跳很遠 (*)
order: 7
description: 從模式的最後一個字元開始比較，失配時用「壞字元」與「好後綴」兩條規則決定可以跳多遠；Horspool 簡化版、完整 Boyer-Moore 的前處理，以及它為什麼在實務上常常比 KMP 快
tags:
  - 字串
  - Boyer-Moore
  - 字串匹配
date: '2026-12-06'
draft: false
---

# Boyer-Moore：從右往左比、一次跳很遠 (*)

KMP 保證最壞 O(n + m)，但每個文字字元至少看一次。Boyer-Moore 反過來：**從模式的最右邊開始比**，一旦失配，常常可以一次跳過好幾個字元——文字越長、字元集越大、模式越長，跳得越遠。編輯器的「尋找」和 `grep` 都用它的變形。

## 1. 壞字元規則

對齊位置 `s`，從 `p` 的最後一個字元往左比較。在 `p[j]` 失配，文字的字元是 `c = t[s + j]`（**壞字元**）。

- 如果 `c` 出現在 `p[0..j)` 裡，把 `p` 中**最右邊的那個 c** 對齊到這裡。
- 如果 `c` 根本不在 `p` 裡，整個 `p` 可以跳過 `c`。

```
t: ...  x  a  b  d  a  b  c ...
p:      a  b  c  a  b  c
                 ↑ 從右往左，在 p[2]='c' 對上 t='d' 失配；d 不在 p 裡
        → p 直接移到 d 的右邊
```

```python
def last_occurrence(p):
    return {c: i for i, c in enumerate(p)}     # 後面的覆蓋前面的：最右邊的位置
```

### Horspool 簡化版

只用壞字元規則，而且固定看**對齊視窗最後一個字元** `t[s + m − 1]` 決定跳多遠。實作很短，平均表現很好：

```python
def horspool(t, p):
    n, m = len(t), len(p)
    if m == 0:
        return list(range(n + 1))
    shift = {c: m - 1 - i for i, c in enumerate(p[:-1])}   # 不含最後一個字元
    res, s = [], 0
    while s <= n - m:
        j = m - 1
        while j >= 0 and p[j] == t[s + j]:
            j -= 1
        if j < 0:
            res.append(s)
        s += shift.get(t[s + m - 1], m)
    return res
```

`shift[c]` = `c` 在 `p[0..m−2]` 中最右邊的位置到結尾的距離；不在裡面就跳 m。

## 2. 好後綴規則

失配時，`p[j+1..m)` 這段**已經匹配成功**（好後綴 `u`）。下一個對齊位置必須讓 `t` 裡的這段 `u` 仍然對得上：

1. 在 `p` 裡找**另一個** `u` 的出現（而且它左邊的字元和 `p[j]` 不同，否則一樣會失配），對齊過去；
2. 找不到的話，找 `p` 的某個前綴，它等於 `u` 的某個後綴，對齊過去；
3. 都沒有，整個跳過。

這個表只和 `p` 有關，O(m) 前處理：

```python
def good_suffix_shift(p):
    """shift[j + 1] = 在 p[j] 失配時，好後綴規則允許的位移；shift[0] = 完全匹配後的位移。"""
    m = len(p)
    shift = [0] * (m + 1)
    border = [0] * (m + 1)              # border[i]：p[i:] 最長的「真」邊界的起點
    i, j = m, m + 1
    border[i] = j
    while i > 0:                        # 情況 1：好後綴在 p 中另外出現
        while j <= m and p[i - 1] != p[j - 1]:
            if shift[j] == 0:
                shift[j] = j - i
            j = border[j]
        i -= 1
        j -= 1
        border[i] = j
    j = border[0]                       # 情況 2：好後綴的後綴是 p 的前綴
    for i in range(m + 1):
        if shift[i] == 0:
            shift[i] = j
        if i == j:
            j = border[j]
    return shift
```

## 3. 完整的 Boyer-Moore

失配時，兩條規則各給一個位移，**取較大的**（兩條都是「不可能錯過匹配」的位移，取大的跳得更遠）。

```python
def boyer_moore(t, p):
    n, m = len(t), len(p)
    if m == 0:
        return list(range(n + 1))
    last = last_occurrence(p)
    gs = good_suffix_shift(p)
    res, s = [], 0
    while s <= n - m:
        j = m - 1
        while j >= 0 and p[j] == t[s + j]:
            j -= 1
        if j < 0:
            res.append(s)
            s += gs[0]
        else:
            bad = j - last.get(t[s + j], -1)     # 可能 ≤ 0，所以要和好後綴取 max
            s += max(gs[j + 1], bad)
    return res
```

```cpp
vector<int> horspool(const string &t, const string &p) {
    int n = t.size(), m = p.size();
    vector<int> res;
    if (m == 0 || m > n) return res;
    int shift[256];
    fill(shift, shift + 256, m);
    for (int i = 0; i + 1 < m; i++) shift[(unsigned char)p[i]] = m - 1 - i;
    for (int s = 0; s <= n - m; s += shift[(unsigned char)t[s + m - 1]]) {
        int j = m - 1;
        while (j >= 0 && p[j] == t[s + j]) j--;
        if (j < 0) res.push_back(s);
    }
    return res;
}
```

## 4. 複雜度與比較

| 演算法 | 前處理 | 最好 | 最壞 | 特色 |
| --- | --- | --- | --- | --- |
| 暴力 | — | O(n) | O(nm) | 最簡單 |
| [KMP](/articles/14/05_kmp) | O(m) | O(n) | O(n + m) | 穩定、文字只掃一次 |
| [Rabin-Karp](/articles/14/06_rabin_karp) | O(m) | O(n) | O(nm) | 容易推廣到多模式 |
| Horspool | O(m + σ) | **O(n / m)** | O(nm) | 短、實務很快 |
| Boyer-Moore | O(m + σ) | **O(n / m)** | O(n + m)* | 最快的單模式匹配之一 |

\* 找第一個出現時；要找所有出現並保證線性，需要加上 Galil 規則。σ 是字元集大小。

**次線性**：模式越長，每次跳得越遠，所以英文文字中找長單字時，看的字元可能遠少於 n。面試很少要求實作，但要能說出「從右往左比 + 兩條跳躍規則」的想法。

## 5. 常見錯誤

1. **壞字元位移是負的**：壞字元在 `p` 中最右的位置可能在 `j` 的右邊，單獨使用會倒退，必須和好後綴取 max（或像 Horspool 一樣改看視窗最後一個字元）。
2. **Horspool 的表包含了最後一個字元**：會讓 `shift = 0`，無窮迴圈。
3. **完全匹配後只移一格**：可以用 `gs[0]`（模式的週期）跳。

## 練習

- 對拍：隨機字串（小字元集更容易測出錯誤），比較 `boyer_moore`、`horspool` 與暴力
- [28. Find the Index of the First Occurrence in a String](https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/)：用 Horspool 寫一次

下一篇：[14-8 Z 函數](/articles/14/08_z_function)。
