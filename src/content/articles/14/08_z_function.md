---
title: 14-8. Z 函數 (*)
order: 8
description: 計算每個後綴與整個字串的最長共同前綴，以最右匹配區間在 O(n) 內完成，並應用於字串匹配與最短週期
tags:
  - 字串
  - Z 函數
  - 字串匹配
date: '2026-12-06'
draft: false
---

# Z 函數 (*)

`z[i]` = 字串 `s` 和它的後綴 `s[i:]` 的**最長共同前綴**長度（`z[0]` 通常定為 0 或 n）。

例如 `s = "aabcaabxaaz"`：`z[4] = 3`，因為 `s[4:] = "aabxaaz"` 和 `s` 的前 3 個字元 `"aab"` 相同。

## 1. 線性時間演算法

暴力對每個 i 往後比是 O(n²)。改進的關鍵：維護**右端最遠的匹配段** `[l, r)`，表示 `s[l:r] == s[0:r−l]`。

處理 `i` 時，如果 `i < r`，`s[i:r]` 就等於 `s[i−l : r−l]`，所以 `z[i]` 至少是 `min(r − i, z[i − l])`（後面的部分不知道，再往後比）。

<array-viz data-id="z-function"></array-viz>

```python
def z_function(s):
    n = len(s)
    z = [0] * n
    l = r = 0
    for i in range(1, n):
        if i < r:
            z[i] = min(r - i, z[i - l])          # 借用鏡像位置的結果
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if i + z[i] > r:
            l, r = i, i + z[i]
    return z
```

```cpp
vector<int> zFunction(const string &s) {
    int n = s.size();
    vector<int> z(n);
    for (int i = 1, l = 0, r = 0; i < n; i++) {
        if (i < r) z[i] = min(r - i, z[i - l]);
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
        if (i + z[i] > r) l = i, r = i + z[i];
    }
    return z;
}
```

**O(n) 的證明**：`while` 迴圈每多比對成功一次，`r` 就往右移一格（借用的部分不會超過 `r`，超過 `r` 之後的比對都會推進 `r`）。`r` 最多到 n，所以總共 O(n)。

## 2. 字串匹配

對 `p + '$' + t` 算 Z 函數（`$` 不出現在兩個字串中）。`t` 中的位置 `i` 是匹配起點 ⇔ `z[m + 1 + i] == m`。

```python
def z_search(t, p):
    if not p:
        return list(range(len(t) + 1))
    m = len(p)
    z = z_function(p + '\x00' + t)
    return [i - m - 1 for i in range(m + 1, len(z)) if z[i] >= m]
```

## 3. 應用

### 最短週期

`s` 的最短週期是最小的 `p ≥ 1`，使得 `p + z[p] == n`（後面的部分等於前綴，延伸到結尾），沒有就是 n。如果還要求 `p` 整除 n，就是「由某個子字串重複組成」（[459](https://leetcode.com/problems/repeated-substring-pattern/)）。

```python
def smallest_period(s):
    n = len(s)
    z = z_function(s)
    for p in range(1, n):
        if p + z[p] == n:
            return p
    return n
```

### 例題 1：[2223. Sum of Scores of Built Strings](https://leetcode.com/problems/sum-of-scores-of-built-strings/)

把 `s` 的每個後綴 `s[i:]` 和 `s` 的最長共同前綴加總——就是 Z 函數的總和（`z[0]` 算 n）。

```python
def sum_scores(s):
    return len(s) + sum(z_function(s)[1:])
```

### 例題 2：[3031. Minimum Time to Revert Word to Initial State II](https://leetcode.com/problems/minimum-time-to-revert-word-to-initial-state-ii/)

每秒刪掉開頭 k 個字元、在結尾加上任意 k 個字元。最少幾秒（> 0）回到原本的字串？

t 秒後，原字串只剩 `s[t·k:]` 在開頭，後面的字元可以任意選。所以要 `s[t·k:]` 等於 `s` 的前綴，也就是 `z[t·k] == n − t·k`；或 `t·k ≥ n`（全部換掉）。

```python
def minimum_time_to_initial_state(word, k):
    n = len(word)
    z = z_function(word)
    t = 1
    while t * k < n and z[t * k] != n - t * k:
        t += 1
    return t
```

### 例題 3：[1392. Longest Happy Prefix](https://leetcode.com/problems/longest-happy-prefix/)

最長的、同時是前綴和後綴的真子字串：找最小的 `i` 使得 `i + z[i] == n`，答案長 `n − i`。

```python
def longest_prefix_z(s):
    n = len(s)
    z = z_function(s)
    for i in range(1, n):
        if i + z[i] == n:
            return s[i:]
    return ''
```

## 4. 與 KMP 前綴函數的比較

| | 前綴函數 pi | Z 函數 |
| --- | --- | --- |
| 定義 | 以 i **結尾**的最長「前綴 = 後綴」 | 從 i **開始**和整個字串的共同前綴 |
| 匹配 | `p + '#' + t`，看 `pi == m` | `p + '$' + t`，看 `z == m` |
| 直觀程度 | 跳轉比較抽象 | 比較直觀 |
| 串流處理 | 可以一個字元一個字元讀 | 需要整個字串 |

兩者能互相轉換，能解決的問題幾乎相同。選一個熟練即可。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 計算 Z 函數 | O(n) | O(n) |
| 字串匹配 | O(n + m) | O(n + m) |

## 6. 常見錯誤

1. **借用時沒有取 `min(r − i, ...)`**：超過 `r` 的部分沒有驗證過。
2. **分隔字元出現在字串裡**。
3. **`z[0]` 的定義**：有的題目要算成 n，有的要排除。
4. **忘了更新 `[l, r)`**：會退化成 O(n²)。

## 練習

- [2223](https://leetcode.com/problems/sum-of-scores-of-built-strings/)、[3031](https://leetcode.com/problems/minimum-time-to-revert-word-to-initial-state-ii/)、[1392](https://leetcode.com/problems/longest-happy-prefix/)（本篇例題）
- [459. Repeated Substring Pattern](https://leetcode.com/problems/repeated-substring-pattern/)：用最短週期
- [28. Find the Index of the First Occurrence in a String](https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/)：用 Z 函數寫一次

下一篇：[14-9 Manacher 演算法](/articles/14/09_manacher)。
