---
title: 14-5. KMP 演算法
order: 5
description: 前綴函數的定義與線性計算方法、O(n + m) 的字串匹配，以及重複子字串、最短回文與最長相同前後綴的應用
tags:
  - 字串
  - KMP
  - 前綴函數
  - 字串匹配
date: '2026-12-06'
draft: false
---

# KMP 演算法

問題：在文字 `t`（長 n）裡找模式 `p`（長 m）所有出現的位置。

## 1. 暴力匹配的重複比較

```python
def brute_force_search(t, p):
    return [i for i in range(len(t) - len(p) + 1) if t[i:i + len(p)] == p]
```

最壞 O(nm)，例如 `t = "aaaa…ab"`、`p = "aaab"`：每個起點都比較了許多個 `a` 才失敗，然後起點只往右移一格，**把剛剛比過的又比一次**。

KMP 的原理：失配時，已比對成功的區段 `p[0..j)` 為已知資訊。下一個可能的對齊位置，取決於 `p[0..j)` **自己的前綴和後綴有多少重疊**——這只和 `p` 有關，可以事先算好。

## 2. 前綴函數

`pi[i]` = `p[0..i]` 這個字串中，**最長的、相同的真前綴與真後綴**的長度（真：不能是整個字串）。

例如 `p = "ababcabab"`：`pi[8] = 4`，因為 `"ababcabab"` 的前綴 `"abab"` 和後綴 `"abab"` 相同。

<array-viz data-id="kmp-prefix"></array-viz>

**如何算**：假設已知 `pi[i − 1] = k`，也就是 `p[0..k)` 等於以 `i − 1` 結尾的後綴。

- 如果 `p[i] == p[k]`：直接延長，`pi[i] = k + 1`。
- 否則要找**下一個較短的候選**：它必須同時是 `p[0..k)` 的後綴和前綴，也就是 `pi[k − 1]`。一路往回跳，直到能延長或 k = 0。

```python
def prefix_function(p):
    pi = [0] * len(p)
    for i in range(1, len(p)):
        k = pi[i - 1]
        while k and p[i] != p[k]:
            k = pi[k - 1]                 # 換下一個較短的候選
        if p[i] == p[k]:
            k += 1
        pi[i] = k
    return pi
```

```cpp
vector<int> prefixFunction(const string &p) {
    int n = p.size();
    vector<int> pi(n);
    for (int i = 1; i < n; i++) {
        int k = pi[i - 1];
        while (k && p[i] != p[k]) k = pi[k - 1];
        if (p[i] == p[k]) k++;
        pi[i] = k;
    }
    return pi;
}
```

**O(m) 的證明**：`k` 每一輪最多 +1，往回跳時嚴格變小但不會小於 0，所以總共跳的次數 ≤ 總共增加的次數 ≤ m。

## 3. 匹配

掃描 `t` 時維護 `j` = 目前已經和 `p` 匹配的長度。失配時 `j = pi[j − 1]`，`t` 的指標**永遠不回頭**。

```python
def kmp_search(t, p):
    if not p:
        return list(range(len(t) + 1))
    pi = prefix_function(p)
    res, j = [], 0
    for i, c in enumerate(t):
        while j and c != p[j]:
            j = pi[j - 1]
        if c == p[j]:
            j += 1
        if j == len(p):                   # 完整匹配，起點是 i - m + 1
            res.append(i - len(p) + 1)
            j = pi[j - 1]                 # 繼續找下一個（允許重疊）
    return res
```

```cpp
vector<int> prefixFunction(const string &p);   // 上面的前綴函數

vector<int> kmpSearch(const string &t, const string &p) {
    vector<int> pi = prefixFunction(p), res;
    int m = p.size();
    for (int i = 0, j = 0; i < (int)t.size(); i++) {
        while (j && t[i] != p[j]) j = pi[j - 1];
        if (t[i] == p[j]) j++;
        if (j == m) {
            res.push_back(i - m + 1);
            j = pi[j - 1];
        }
    }
    return res;
}
```

O(n + m)。另一種寫法：對 `p + '#' + t` 算前綴函數，`pi` 值等於 `m` 的位置就是匹配（`#` 不能出現在兩個字串中）。

### 例題 1：[28. Find the Index of the First Occurrence in a String](https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/)

```python
def str_str(haystack, needle):
    res = kmp_search(haystack, needle)
    return res[0] if res else -1
```

## 4. 應用

### 例題 2：[459. Repeated Substring Pattern](https://leetcode.com/problems/repeated-substring-pattern/)

`s` 能不能由某個子字串重複多次組成？設 `L = n − pi[n − 1]`（最短週期）。`s` 是某個字串重複而成 ⇔ `pi[n − 1] > 0` 而且 `n` 能被 `L` 整除。

理由：`pi[n−1] = n − L` 表示 `s[i] = s[i + L]` 對所有合法的 i 成立，所以 `s` 以 L 為週期；整除時恰好是 `n / L` 個完整的重複。

```python
def repeated_substring_pattern(s):
    n = len(s)
    pi = prefix_function(s)
    L = n - pi[-1]
    return pi[-1] > 0 and n % L == 0
```

### 例題 3：[1392. Longest Happy Prefix](https://leetcode.com/problems/longest-happy-prefix/)

最長的、同時是前綴和後綴的真子字串——就是 `pi[n − 1]` 的定義。

```python
def longest_prefix(s):
    return s[:prefix_function(s)[-1]]
```

### 例題 4：[214. Shortest Palindrome](https://leetcode.com/problems/shortest-palindrome/)

只能在前面加字元，最短的回文是什麼？要找 `s` **最長的回文前綴** `s[0..k)`，再把剩下部分反轉加到前面。

回文前綴 = 「是前綴，而且反轉後是 `reversed(s)` 的後綴」。所以對 `s + '#' + reversed(s)` 算前綴函數，最後一個值就是 k。

```python
def shortest_palindrome(s):
    pi = prefix_function(s + '#' + s[::-1])
    k = pi[-1]
    return s[k:][::-1] + s
```

### 例題 5：[686. Repeated String Match](https://leetcode.com/problems/repeated-string-match/)

`a` 至少重複幾次，`b` 才會是它的子字串？重複到長度 ≥ `len(b)` 後，最多再多一次就夠了（`b` 的起點只可能在第一個 `a` 裡）。

```python
def repeated_string_match(a, b):
    k = -(-len(b) // len(a))              # 向上取整
    for times in (k, k + 1):
        if kmp_search(a * times, b):
            return times
    return -1
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 計算前綴函數 | O(m) | O(m) |
| 匹配 | O(n + m) | O(m) |

## 6. 常見錯誤

1. **`pi` 失配時寫成 `k = pi[k]`**：要跳到 `pi[k − 1]`（長度 k 的前綴，最後一個索引是 k − 1）。
2. **找到匹配後 `j` 歸 0**：會漏掉重疊的匹配，要 `j = pi[j − 1]`。
3. **分隔字元出現在字串裡**：`p + '#' + t` 的 `#` 必須不在字元集中。
4. **把 KMP 的 pi 和 Z 函數混淆**：pi 看「以 i 結尾」，Z 看「從 i 開始」（[14-8](/articles/14/08_z_function)）。

## 練習

- [28](https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/)、[459](https://leetcode.com/problems/repeated-substring-pattern/)、[1392](https://leetcode.com/problems/longest-happy-prefix/)、[214](https://leetcode.com/problems/shortest-palindrome/)、[686](https://leetcode.com/problems/repeated-string-match/)（本篇例題）
- [796. Rotate String](https://leetcode.com/problems/rotate-string/)：在 `s + s` 裡找 `goal`
- [1408. String Matching in an Array](https://leetcode.com/problems/string-matching-in-an-array/)
- 技巧課程：[字串匹配・KMP](/patterns/str-kmp)

下一篇：[14-6 Rabin-Karp 演算法](/articles/14/06_rabin_karp)。
