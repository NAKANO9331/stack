---
title: 14-12. 字串壓縮與巢狀解碼 (*)
order: 12
description: 遊程編碼的原地實作、外觀數列、巢狀字串解碼、刪除字元的最佳化壓縮，以及 Huffman 與 LZ77 的原理
tags:
  - 字串
  - 壓縮
  - 堆疊
  - 動態規劃
date: '2026-12-06'
draft: false
---

# 字串壓縮與巢狀解碼 (*)

壓縮的本質是**找出重複**並用更短的方式表示。面試題主要是三種：

| 題型 | 重點 | 代表題 |
| --- | --- | --- |
| 遊程編碼（RLE） | 連續相同的字元寫成「字元 + 次數」 | 443、38 |
| 巢狀解碼 | `3[a2[c]]`：堆疊 | 394 |
| 最佳化壓縮 | 刪除 / 選擇讓結果最短：DP | 1531 |

## 1. 遊程編碼

### 例題 1：[443. String Compression](https://leetcode.com/problems/string-compression/)

`["a","a","b","b","c","c","c"]` → `["a","2","b","2","c","3"]`，**原地**修改，回傳新長度。次數為 1 時不寫；次數 ≥ 10 時寫成多個字元。

讀指標 `i` 找出每一段，寫指標 `w` 寫入結果。寫入的長度永遠 ≤ 讀過的長度，所以不會覆蓋還沒讀的資料。

```python
def compress(chars):
    w = i = 0
    n = len(chars)
    while i < n:
        j = i
        while j < n and chars[j] == chars[i]:
            j += 1
        chars[w] = chars[i]
        w += 1
        if j - i > 1:
            for d in str(j - i):
                chars[w] = d
                w += 1
        i = j
    return w
```

```cpp
int compress(vector<char> &chars) {
    int n = chars.size(), w = 0;
    for (int i = 0, j; i < n; i = j) {
        for (j = i; j < n && chars[j] == chars[i]; j++) {}
        chars[w++] = chars[i];
        if (j - i > 1)
            for (char d : to_string(j - i)) chars[w++] = d;
    }
    return w;
}
```

### 例題 2：[38. Count and Say](https://leetcode.com/problems/count-and-say/)

`1 → 11 → 21 → 1211 → 111221 → …`：每一項是前一項的「次數 + 字元」描述。

```python
def count_and_say(n):
    s = '1'
    for _ in range(n - 1):
        out, i = [], 0
        while i < len(s):
            j = i
            while j < len(s) and s[j] == s[i]:
                j += 1
            out.append(str(j - i) + s[i])
            i = j
        s = ''.join(out)
    return s
```

## 2. 巢狀解碼

### 例題 3：[394. Decode String](https://leetcode.com/problems/decode-string/)

`"3[a2[c]]"` → `"accaccacc"`。遇到 `[` 就把「目前的字串、重複次數」推進堆疊，開始一個新的內層；遇到 `]` 就把內層重複 k 次，接回外層。

```python
def decode_string(s):
    stack = []
    cur, num = [], 0
    for ch in s:
        if ch.isdigit():
            num = num * 10 + int(ch)          # 次數可能有好幾位數
        elif ch == '[':
            stack.append((cur, num))
            cur, num = [], 0
        elif ch == ']':
            outer, k = stack.pop()
            outer.append(''.join(cur) * k)
            cur = outer
        else:
            cur.append(ch)
    return ''.join(cur)
```

```cpp
string decodeString(const string &s) {
    vector<pair<string, int>> st;
    string cur;
    int num = 0;
    for (char ch : s) {
        if (isdigit((unsigned char)ch)) num = num * 10 + (ch - '0');
        else if (ch == '[') st.push_back({cur, num}), cur.clear(), num = 0;
        else if (ch == ']') {
            auto [outer, k] = st.back();
            st.pop_back();
            string rep;
            while (k--) rep += cur;
            cur = outer + rep;
        } else cur += ch;
    }
    return cur;
}
```

### 例題 4：反過來——壓縮成最短的 `k[...]`

[471. Encode String with Shortest Length](https://leetcode.com/problems/encode-string-with-shortest-length/)：區間 DP，`dp[i][j]` 是 `s[i..j]` 的最短編碼，可以切成兩段，或者找它的最短週期寫成 `k[週期的編碼]`。（答案不唯一，例如 `"aaaaaaaaaa"` 的 `"10[a]"` 和 `"a9[a]"` 一樣長。）最短週期可以用 `(t + t).find(t, 1)` 求：

```python
def encode(s):
    n = len(s)
    dp = [[''] * n for _ in range(n)]
    for length in range(1, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            t = s[i:j + 1]
            best = t
            if length >= 5:                    # 長度 < 5 時編碼不會更短
                for k in range(i, j):
                    if len(dp[i][k]) + len(dp[k + 1][j]) < len(best):
                        best = dp[i][k] + dp[k + 1][j]
                p = (t + t).find(t, 1)        # 最短週期
                if p < length:
                    cand = f'{length // p}[{dp[i][i + p - 1]}]'
                    if len(cand) < len(best):
                        best = cand
            dp[i][j] = best
    return dp[0][n - 1] if n else ''
```

`(t + t).find(t, 1)` 回傳最小的 `p > 0` 使 `t` 旋轉 p 位後不變，當 `p < len(t)` 時 `p` 必定整除 `len(t)`，`t` 就是 `t[:p]` 重複 `len(t) / p` 次。

## 3. 刪除字元的最佳化壓縮

### 例題 5：[1531. String Compression II](https://leetcode.com/problems/string-compression-ii/)

最多刪除 `k` 個字元，讓 RLE（次數 1 不寫）的長度最短。

`dp(i, k)` = `s[i:]` 最多刪 k 個時的最短長度。在位置 `i`：

- 刪掉 `s[i]`：`dp(i + 1, k − 1)`。
- 保留 `s[i]`，讓它當一段的開頭：往後掃到 `j`，把 `s[i..j]` 中**和 `s[i]` 不同的**都刪掉（`diff` 個），這段變成 `same` 個 `s[i]`：`cost(same) + dp(j + 1, k − diff)`。

`cost(c)` = 1（c = 1）、2（c < 10）、3（c < 100）、4（c = 100）。

```python
from functools import lru_cache


def get_length_of_optimal_compression(s, k):
    n = len(s)

    def cost(c):
        return 1 if c == 1 else 2 if c < 10 else 3 if c < 100 else 4

    @lru_cache(None)
    def dp(i, k):
        if k < 0:
            return float('inf')
        if n - i <= k:                         # 剩下的全刪
            return 0
        best = dp(i + 1, k - 1)                # 刪掉 s[i]
        same = diff = 0
        for j in range(i, n):
            if s[j] == s[i]:
                same += 1
            else:
                diff += 1
                if diff > k:
                    break
            best = min(best, cost(same) + dp(j + 1, k - diff))
        return best

    return dp(0, k)
```

O(n² k)。

## 4. 通用壓縮演算法

- **Huffman 編碼**：出現越多的字元用越短的位元串。建樹方式就是[每次合併頻率最小的兩個](/articles/13/03_heap_greedy)。
- **LZ77**（zip、gzip 的核心）：遇到之前出現過的片段，就寫成「往回 d 個字元，複製 L 個」。尋找最長的重複片段需要雜湊或後綴結構。

```python
def lz77_decode(tokens):
    """tokens: [(往回距離 d, 長度 L, 下一個字元), ...]；d = 0 表示沒有複製。"""
    out = []
    for d, L, ch in tokens:
        start = len(out) - d
        for t in range(L):
            out.append(out[start + t])         # 可以和正在寫的部分重疊（例如 d = 1 會重複最後一個字元）
        if ch:
            out.append(ch)
    return ''.join(out)
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 遊程編碼（原地） | O(n) | O(1) |
| 巢狀解碼 | O(輸出長度) | O(輸出長度) |
| 刪除 k 個字元的最佳化壓縮 | O(n²k) | O(nk) |

## 6. 常見錯誤

1. **443 次數 ≥ 10 時只寫一個字元**。
2. **394 次數只讀一位數**：`"10[a]"`。
3. **394 在 Python 裡對字串反覆 `+=`**：用 list 累積。
4. **1531 刪除時忘了 `n − i ≤ k` 可以全部刪掉**。
5. **LZ77 解碼時一次切片複製**：當 `L > d` 時要逐一複製（重疊）。

## 練習

- [443](https://leetcode.com/problems/string-compression/)、[38](https://leetcode.com/problems/count-and-say/)、[394](https://leetcode.com/problems/decode-string/)、[471](https://leetcode.com/problems/encode-string-with-shortest-length/)、[1531](https://leetcode.com/problems/string-compression-ii/)（本篇例題）
- [271. Encode and Decode Strings](https://leetcode.com/problems/encode-and-decode-strings/)：見 [14-1](/articles/14/01_string_manipulation)
- [604. Design Compressed String Iterator](https://leetcode.com/problems/design-compressed-string-iterator/)

回到本章：[14 字串總覽](/articles/14/00_introduction)。
