---
title: 14-6. Rabin-Karp 演算法 (*)
order: 6
description: 以多項式滾動雜湊進行字串匹配；說明碰撞處理、模數與底數的選擇，以及多個等長模式的搜尋
tags:
  - 字串
  - Rabin-Karp
  - 滾動雜湊
  - 字串匹配
date: '2026-12-06'
draft: false
---

# Rabin-Karp 演算法 (*)

比較兩個長度 m 的字串要 O(m)。如果每個字串都先變成一個**數字**（雜湊值），比較就是 O(1)。Rabin-Karp 的關鍵是：**相鄰視窗的雜湊值可以 O(1) 互相推出**。

## 1. 多項式雜湊

把字串當成 B 進位的數，對一個大質數取餘數：

```
h("c₀c₁…c_{m−1}") = c₀·B^(m−1) + c₁·B^(m−2) + … + c_{m−1}   (mod M)
```

視窗右移一格（去掉 `c_old`、加上 `c_new`）：

```
h_new = (h_old − c_old · B^(m−1)) · B + c_new   (mod M)
```

<array-viz data-id="rolling-hash"></array-viz>

上面的演示刻意用了很小的模數 101，所以出現了**碰撞**：雜湊值相同但字串不同。因此雜湊相同時要**逐字確認**，或用夠大的模數讓碰撞機率可以忽略。

## 2. 實作

```python
def rabin_karp(t, p, base=131, mod=(1 << 61) - 1):
    n, m = len(t), len(p)
    if m == 0:
        return list(range(n + 1))
    if m > n:
        return []
    hp = ht = 0
    for i in range(m):
        hp = (hp * base + ord(p[i])) % mod
        ht = (ht * base + ord(t[i])) % mod
    power = pow(base, m - 1, mod)
    res = []
    for i in range(n - m + 1):
        if ht == hp and t[i:i + m] == p:  # 雜湊相同再確認
            res.append(i)
        if i + m < n:
            ht = ((ht - ord(t[i]) * power) * base + ord(t[i + m])) % mod
    return res
```

```cpp
vector<int> rabinKarp(const string &t, const string &p) {
    const unsigned long long MOD = 1000000007ULL, B = 131;
    int n = t.size(), m = p.size();
    vector<int> res;
    if (m == 0 || m > n) return res;
    unsigned long long hp = 0, ht = 0, power = 1;
    for (int i = 0; i < m; i++) {
        hp = (hp * B + (unsigned char)p[i]) % MOD;
        ht = (ht * B + (unsigned char)t[i]) % MOD;
        if (i) power = power * B % MOD;
    }
    for (int i = 0; i + m <= n; i++) {
        if (ht == hp && t.compare(i, m, p) == 0) res.push_back(i);
        if (i + m < n) {
            ht = (ht + MOD - (unsigned char)t[i] * power % MOD) % MOD;   // 先加 MOD 避免變成負數
            ht = (ht * B + (unsigned char)t[i + m]) % MOD;
        }
    }
    return res;
}
```

**時間**：期望 O(n + m)。每次雜湊相同都要 O(m) 確認，如果真正的匹配許多（例如 `t = "aaaa…"`、`p = "aa"`），最壞仍是 O(nm)——這種情況用 [KMP](/articles/14/05_kmp) 更穩。

## 3. 參數選擇

- **模數 M**：大質數。兩個不同字串雜湊相同的機率約 `m / M`（多項式最多有 m − 1 個根）。`M = 10⁹ + 7` 時，比較 10⁶ 對就可能出現碰撞；`M = 2⁶¹ − 1` 就安全得多。
- **底數 B**：大於字元集大小，並且最好**隨機選**，避免被特意構造的輸入攻擊（例如 Codeforces 上的 anti-hash 測資）。
- **雙模數**：用兩組 `(B, M)` 同時算，兩個都相同才算相同，碰撞機率相乘。
- **不要對 2⁶⁴ 自然溢位取餘數**：對 Thue–Morse 字串會大量碰撞。

## 4. 應用

### 例題 1：[187. Repeated DNA Sequences](https://leetcode.com/problems/repeated-dna-sequences/)

找出所有出現超過一次、長度 10 的子字串。字元只有 4 種，每個字元用 2 個位元，10 個字元恰好 20 位元——**這個雜湊是完美的**（不會碰撞），不需要確認。

```python
def find_repeated_dna_sequences(s):
    code = {'A': 0, 'C': 1, 'G': 2, 'T': 3}
    L, mask = 10, (1 << 20) - 1
    seen, added, out = set(), set(), []
    h = 0
    for i, c in enumerate(s):
        h = ((h << 2) | code[c]) & mask      # 左移去掉最舊的字元
        if i >= L - 1:
            if h in seen and h not in added:
                added.add(h)
                out.append(s[i - L + 1:i + 1])
            seen.add(h)
    return out
```

### 例題 2：多個等長模式

要在 `t` 裡找 k 個長度都是 m 的模式：把所有模式的雜湊放進集合，滾動一次 `t` 即可，O(n + km)，KMP 要做 k 次。（長度不同的多模式用 [AC 自動機](/articles/14/11_ac_automation)。）

```python
def multi_pattern_search(t, patterns, base=131, mod=(1 << 61) - 1):
    """patterns 長度都相同；回傳 [(位置, 模式), ...]。"""
    m = len(patterns[0])
    if m > len(t):
        return []

    def h(s):
        v = 0
        for c in s:
            v = (v * base + ord(c)) % mod
        return v
    table = {}
    for p in patterns:
        table.setdefault(h(p), set()).add(p)
    power = pow(base, m - 1, mod)
    cur = h(t[:m])
    res = []
    for i in range(len(t) - m + 1):
        if cur in table and t[i:i + m] in table[cur]:
            res.append((i, t[i:i + m]))
        if i + m < len(t):
            cur = ((cur - ord(t[i]) * power) * base + ord(t[i + m])) % mod
    return res
```

### 例題 3：[1044. Longest Duplicate Substring](https://leetcode.com/problems/longest-duplicate-substring/)

「長度 L 的子字串有沒有重複」具有單調性（L 有重複，L − 1 也有），所以**二分搜尋 L**，每次用滾動雜湊檢查。完整做法見 [14-10 字串雜湊](/articles/14/10_string_hashing)。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 單一模式 | 期望 O(n + m)，最壞 O(nm) | O(1) |
| k 個等長模式 | 期望 O(n + km) | O(k) |

## 6. 常見錯誤

1. **減法後變負數**：Python 的 `%` 會處理；C++ 要先加 `M`。
2. **C++ 乘法溢位**：`M` 約 10⁹ 時乘積 < 10¹⁸，用 `unsigned long long` 可以；`M = 2⁶¹ − 1` 要用 `__int128`。
3. **雜湊相同就當作相同**：碰撞機率不是 0，要嘛確認、要嘛用夠大的模數 / 雙模數並接受極小的風險。
4. **`B^(m−1)` 寫成 `B^m`**。

## 練習

- [28](https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/)、[187](https://leetcode.com/problems/repeated-dna-sequences/)、[1044](https://leetcode.com/problems/longest-duplicate-substring/)
- [1923. Longest Common Subpath](https://leetcode.com/problems/longest-common-subpath/)：二分 + 滾動雜湊（陣列版）
- 技巧課程：[子字串・集合與雜湊](/patterns/str-hash)

下一篇：[14-7 Boyer-Moore 演算法](/articles/14/07_boyer_moore)。
