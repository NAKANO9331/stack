---
title: 14-10. 字串雜湊 (*)
order: 10
description: 以前綴雜湊在 O(1) 內取得任意子字串的雜湊值，並結合二分搜尋求最長重複子字串與比較字典序
tags:
  - 字串
  - 字串雜湊
  - 二分搜尋
date: '2026-12-06'
draft: false
---

# 字串雜湊 (*)

[Rabin-Karp](/articles/14/06_rabin_karp) 的滾動雜湊只能處理「固定長度、逐一往右移」的視窗。把它改成**前綴雜湊**，就能 O(1) 取得**任意**子字串的雜湊值，和[前綴和](/articles/11/01_prefix_sum)的想法完全一樣。

## 1. 前綴雜湊

```
H[0] = 0
H[i + 1] = H[i] · B + s[i]          (mod M)
```

`H[i]` 是前 `i` 個字元的雜湊。子字串 `s[l:r]`（不含 r）的雜湊：

```
hash(l, r) = H[r] − H[l] · B^(r − l)   (mod M)
```

理由：`H[r]` 是 `s[0:r]` 當成 B 進位的數，`H[l] · B^(r−l)` 是把 `s[0:l]` 往左移 `r − l` 位，相減剩下的就是 `s[l:r]`。

```python
import random


class StringHash:
    MOD = (1 << 61) - 1

    def __init__(self, s, base=None):
        self.B = base or random.randrange(10**5, self.MOD - 1)   # 隨機底數，防止刻意構造的碰撞
        n = len(s)
        self.H = [0] * (n + 1)
        self.P = [1] * (n + 1)
        for i, c in enumerate(s):
            self.H[i + 1] = (self.H[i] * self.B + ord(c)) % self.MOD
            self.P[i + 1] = self.P[i] * self.B % self.MOD

    def get(self, l, r):
        """s[l:r] 的雜湊值。"""
        return (self.H[r] - self.H[l] * self.P[r - l]) % self.MOD
```

```cpp
struct StringHash {
    static const unsigned long long M1 = 1000000007ULL, M2 = 998244353ULL;
    unsigned long long B;
    vector<unsigned long long> h1, h2, p1, p2;
    StringHash(const string &s, unsigned long long base = 911382323ULL) : B(base) {
        int n = s.size();
        h1.assign(n + 1, 0), h2.assign(n + 1, 0), p1.assign(n + 1, 1), p2.assign(n + 1, 1);
        for (int i = 0; i < n; i++) {
            h1[i + 1] = (h1[i] * B + (unsigned char)s[i]) % M1;
            h2[i + 1] = (h2[i] * B + (unsigned char)s[i]) % M2;
            p1[i + 1] = p1[i] * B % M1;
            p2[i + 1] = p2[i] * B % M2;
        }
    }
    // 回傳兩個模數下的雜湊，合併成一個 64 位元的值
    unsigned long long get(int l, int r) const {
        unsigned long long a = (h1[r] + M1 - h1[l] * p1[r - l] % M1) % M1;
        unsigned long long b = (h2[r] + M2 - h2[l] * p2[r - l] % M2) % M2;
        return a << 32 | b;
    }
};
```

C++ 版用**雙模數**（兩個約 10⁹ 的質數），乘法不會溢位 `unsigned long long`，碰撞機率約 10⁻¹⁸。底數要小於兩個模數（這裡 911382323 < 998244353）。

## 2. 二分搜尋與雜湊

許多題目問「最長的、滿足某性質的子字串」，而這個性質有**單調性**：長度 L 可以，L − 1 也可以。二分 L，每次用雜湊 O(n) 檢查，總共 O(n log n)。

### 例題 1：[1044. Longest Duplicate Substring](https://leetcode.com/problems/longest-duplicate-substring/)

長度 L 的子字串有重複 ⇒ 長度 L − 1 也有（取它們的前綴）。

```python
def longest_dup_substring_hash(s):
    sh = StringHash(s)
    n = len(s)

    def find(L):
        seen = {}
        for i in range(n - L + 1):
            h = sh.get(i, i + L)
            if h in seen and s[seen[h]:seen[h] + L] == s[i:i + L]:   # 確認，排除碰撞
                return i
            seen.setdefault(h, i)
        return -1

    lo, hi, best = 1, n - 1, ''
    while lo <= hi:
        mid = (lo + hi) // 2
        i = find(mid)
        if i >= 0:
            best = s[i:i + mid]
            lo = mid + 1
        else:
            hi = mid - 1
    return best
```

這裡的確認只在雜湊相同時做；用 2⁶¹ − 1 的模數時幾乎不會發生碰撞。

### 例題 2：[1316. Distinct Echo Substrings](https://leetcode.com/problems/distinct-echo-substrings/)

有幾個**不同的**子字串可以寫成 `a + a`？列舉起點 `i` 和半長 `L`，用雜湊 O(1) 比較兩半，再把整個子字串的雜湊放進集合去重。O(n²)。

```python
def distinct_echo_substrings(text):
    sh = StringHash(text)
    n = len(text)
    seen = set()
    for L in range(1, n // 2 + 1):
        for i in range(n - 2 * L + 1):
            if sh.get(i, i + L) == sh.get(i + L, i + 2 * L):
                seen.add((L, sh.get(i, i + 2 * L)))
    return len(seen)
```

## 3. 比較兩個子字串的字典序

先**二分搜尋最長共同前綴**（LCP），再比較下一個字元。每次 O(log n)。可以用來排序所有後綴（得到[後綴陣列](/articles/14/03_suffix_tree)，O(n log² n)）。

```python
def make_comparator(s):
    sh = StringHash(s)

    def lcp(i, j):
        lo, hi = 0, min(len(s) - i, len(s) - j)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if sh.get(i, i + mid) == sh.get(j, j + mid):
                lo = mid
            else:
                hi = mid - 1
        return lo

    def compare(i, j):
        """比較後綴 s[i:] 和 s[j:]：負數表示前者小。"""
        k = lcp(i, j)
        a = s[i + k] if i + k < len(s) else ''
        b = s[j + k] if j + k < len(s) else ''
        return (a > b) - (a < b)
    return lcp, compare
```

## 4. 適用時機

- **要比較許多對子字串**：雜湊。
- **只找一個模式**：KMP / Z 函數不會碰撞，更可靠。
- **二維**：矩陣也可以做二維前綴雜湊（列用一個底數、行用另一個）。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 前綴雜湊 | 建立 O(n)，查詢 O(1) | O(n) |
| 最長重複子字串 | 期望 O(n log n) | O(n) |
| 比較兩個子字串的字典序 | O(log n) | O(1) |

## 6. 常見錯誤

1. **`H[l] · B^(r − l)` 寫成 `B^r`**。
2. **C++ 減法變負數**：先加 M。
3. **單一小模數（如 10⁹ + 7）比較大量子字串**：生日悖論，約 √M ≈ 3×10⁴ 個值就可能碰撞。用 2⁶¹ − 1 或雙模數。
4. **固定底數被針對**：競賽中用隨機底數。
5. **雜湊相同就當作字串相同，又沒有估計碰撞機率**。

## 練習

- [1044](https://leetcode.com/problems/longest-duplicate-substring/)、[1316](https://leetcode.com/problems/distinct-echo-substrings/)（本篇例題）
- [1062. Longest Repeating Substring](https://leetcode.com/problems/longest-repeating-substring/)：同 1044
- [2156. Find Substring With Given Hash Value](https://leetcode.com/problems/find-substring-with-given-hash-value/)：從右往左滾動
- 技巧課程：[子字串・集合與雜湊](/patterns/str-hash)

下一篇：[14-11 AC 自動機與子序列自動機](/articles/14/11_ac_automation)。
