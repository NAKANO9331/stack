---
title: 12-7. 進階主題：莫比烏斯、分段篩、Miller-Rabin (*)
order: 7
description: 莫比烏斯函數與容斥原理（數互質的對數）、只有 √R 記憶體的分段篩、確定性的 Miller-Rabin 質數判定，以及什麼時候才需要這些工具
tags:
  - 數論
  - 莫比烏斯函數
  - 分段篩
  - Miller-Rabin
date: '2026-12-06'
draft: false
---

# 進階主題：莫比烏斯、分段篩、Miller-Rabin (*)

這一篇的三個工具解決的是前面方法「不夠用」的情況：

| 情況 | 前面的做法 | 問題 | 這一篇 |
| --- | --- | --- | --- |
| 數「互質」的組合 | 兩兩算 gcd | O(n²) | 莫比烏斯 + 容斥 |
| 找 `[L, R]` 的質數，R 到 10¹² | 埃氏篩到 R | 記憶體不夠 | 分段篩 |
| 判斷 10¹⁸ 級的數是不是質數 | 試除到 √n | 10⁹ 次太慢 | Miller-Rabin |

## 1. 莫比烏斯函數與容斥

### 定義

```
μ(1) = 1
μ(n) = 0          若 n 有平方因數（例如 4、12、18）
μ(n) = (−1)^k     若 n 是 k 個不同質數的乘積
```

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| μ(n) | 1 | −1 | −1 | 0 | −1 | 1 | −1 | 0 | 0 | 1 | −1 |

### 核心性質

```
Σ (d | n) μ(d) = 1   若 n = 1
               = 0   若 n > 1
```

理由：`n` 有 `k ≥ 1` 個不同質因數時，μ(d) ≠ 0 的因數 d 就是這 k 個質數的子集，帶號加總是 `C(k,0) − C(k,1) + C(k,2) − … = (1 − 1)^k = 0`。

**這就是容斥原理的代數版本**。把「gcd = 1」換成 `Σ (d | gcd) μ(d)`，就能把「互質」這個條件拆開。

### 線性篩求 μ

```python
def mobius_sieve(n):
    mu = [0] * (n + 1)
    mu[1] = 1
    is_comp = [False] * (n + 1)
    primes = []
    for i in range(2, n + 1):
        if not is_comp[i]:
            primes.append(i)
            mu[i] = -1
        for p in primes:
            if i * p > n:
                break
            is_comp[i * p] = True
            if i % p == 0:
                mu[i * p] = 0            # p² 整除 i·p
                break
            mu[i * p] = -mu[i]
    return mu
```

### 例題：數互質的對數

`1 ≤ a, b ≤ n` 中 `gcd(a, b) = 1` 的有序對有幾個？

```
Σ_a Σ_b [gcd(a,b) = 1] = Σ_a Σ_b Σ (d | gcd) μ(d) = Σ_d μ(d) × ⌊n/d⌋²
```

最後一步交換求和：固定 d，`a`、`b` 都要是 d 的倍數，各有 `⌊n/d⌋` 個。從 O(n²) 降到 O(n)。

```python
def count_coprime_pairs(n):
    mu = mobius_sieve(n)
    return sum(mu[d] * (n // d) ** 2 for d in range(1, n + 1))
```

延伸：陣列 `nums` 裡有幾對互質？令 `cnt[d]` = 有幾個數是 d 的倍數，答案（無序對，i < j）是 `Σ_d μ(d) × C(cnt[d], 2)`。

```python
def coprime_pairs_in_array(nums):
    m = max(nums)
    mu = mobius_sieve(m)
    freq = [0] * (m + 1)
    for x in nums:
        freq[x] += 1
    total = 0
    for d in range(1, m + 1):
        if mu[d] == 0:
            continue
        c = sum(freq[k] for k in range(d, m + 1, d))     # 調和級數，總共 O(m log m)
        total += mu[d] * c * (c - 1) // 2
    return total
```

## 2. 分段篩

要找 `[L, R]` 的質數，`R` 可能到 10¹²、但 `R − L` 只有 10⁶。直接篩到 R 要 10¹² 的陣列，不可能。

觀察：`[L, R]` 裡的合數一定有 ≤ √R 的質因數。所以：

1. 先用普通篩法找出 `≤ √R` 的質數（10⁶ 個以內）。
2. 開長度 `R − L + 1` 的陣列，對每個小質數 `p`，劃掉區間內 `p` 的倍數，從 `max(p², ⌈L/p⌉·p)` 開始。

```python
def segmented_sieve(L, R):
    limit = int(R ** 0.5) + 1
    while limit * limit > R:
        limit -= 1
    small = [True] * (limit + 1)
    base = []
    for i in range(2, limit + 1):
        if small[i]:
            base.append(i)
            for m in range(i * i, limit + 1, i):
                small[m] = False
    seg = [True] * (R - L + 1)
    for p in base:
        start = max(p * p, (L + p - 1) // p * p)
        for m in range(start, R + 1, p):
            seg[m - L] = False
    return [L + i for i, ok in enumerate(seg) if ok and L + i >= 2]
```

時間 O(√R log log √R + (R − L) log log R)，記憶體 O(√R + (R − L))。

## 3. Miller-Rabin 質數判定

### 原理

`p` 是奇質數時，把 `p − 1` 寫成 `d × 2^s`（d 是奇數）。對任何 `a`（不是 p 的倍數），由費馬小定理 `a^(p−1) ≡ 1`，而且 mod 質數時 `x² ≡ 1` 只有 `x ≡ ±1` 兩個解。所以序列

```
a^d, a^(2d), a^(4d), …, a^(2^s · d) = a^(p−1)
```

要嘛第一項就是 1，要嘛中間某一項是 `p − 1`（−1）。

如果某個 `a` 讓這兩件事都不成立，`n` **一定是合數**，`a` 稱為「證人」。

### 確定性版本

對 64 位元以內的數，只要用前 12 個質數 `2, 3, 5, …, 37` 當 `a` 測試，就可以**確定**答案（這是已經被驗證過的結論）。

```python
def is_prime_mr(n):
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False                  # a 是證人，n 是合數
    return True
```

```cpp
using u64 = unsigned long long;
using u128 = unsigned __int128;

u64 mulMod(u64 a, u64 b, u64 m) { return (u128)a * b % m; }

u64 powMod(u64 a, u64 e, u64 m) {
    u64 r = 1;
    a %= m;
    while (e) {
        if (e & 1) r = mulMod(r, a, m);
        a = mulMod(a, a, m);
        e >>= 1;
    }
    return r;
}

bool isPrimeMR(u64 n) {
    if (n < 2) return false;
    for (u64 p : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37})
        if (n % p == 0) return n == p;
    u64 d = n - 1;
    int s = 0;
    while (d % 2 == 0) d /= 2, s++;
    for (u64 a : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37}) {
        u64 x = powMod(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool composite = true;
        for (int r = 1; r < s; r++) {
            x = mulMod(x, x, n);
            if (x == n - 1) {
                composite = false;
                break;
            }
        }
        if (composite) return false;
    }
    return true;
}
```

時間 O(k log³ n)（k = 12），10¹⁸ 也是瞬間完成。C++ 的乘法要用 `__int128`，否則 `a * b` 會溢位。

### 更進一步

- **Pollard's Rho**：配合 Miller-Rabin 分解 10¹⁸ 級的數，期望 O(n^(1/4))。
- **原根、離散對數（BSGS）、二次剩餘**：密碼學與競賽才會用到，面試幾乎不會出現。

## 4. 什麼時候需要這些？

- **面試**：極少。知道「有這些工具」、能說出原理就夠了。
- **競賽**：莫比烏斯反演、分段篩、Miller-Rabin 都是常見工具。
- 判斷標準：先看資料範圍。`n ≤ 10⁷` 用普通篩；單一數 ≤ 10¹² 試除即可；更大才需要 Miller-Rabin。

## 5. 常見錯誤

1. **莫比烏斯線性篩在 `i % p == 0` 時忘了 `break`**：會讓複雜度變差，且 μ 值錯誤。
2. **分段篩的起點**：要 `max(p², ⌈L/p⌉·p)`，否則會把 `p` 自己劃掉；`L = 1` 時 1 要排除。
3. **`int(R ** 0.5)` 的浮點誤差**：要修正。
4. **Miller-Rabin 沒先處理小質數和偶數**。

## 練習

- 對 1..1000 驗證 `count_coprime_pairs(n)` 和暴力相同
- 分段篩 `[10¹², 10¹² + 10⁶]`
- 用 Miller-Rabin 判斷 `2⁶¹ − 1`（是質數）

回到本章：[12 數論總覽](/articles/12/00_introduction)。
