---
title: 12-5. 歐拉函數 (*)
order: 5
description: 由質因數分解推導 φ(n) 的公式、以篩法計算 1 到 n 的 φ、歐拉定理與指數降冪，以及 gcd 求和
tags:
  - 數論
  - 歐拉函數
  - 歐拉定理
date: '2026-12-06'
draft: false
---

# 歐拉函數 (*)

**歐拉函數** `φ(n)`：`1..n` 之中和 `n` 互質（gcd = 1）的整數個數。

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| φ(n) | 1 | 1 | 2 | 2 | 4 | 2 | 6 | 4 | 6 | 4 | 4 |

## 1. 公式

- `p` 是質數：`φ(p) = p − 1`（1..p−1 全都和 p 互質）。
- `p^k`：和 `p^k` 不互質的恰好是 `p` 的倍數，共 `p^(k−1)` 個，所以 `φ(p^k) = p^k − p^(k−1) = p^k (1 − 1/p)`。
- **積性**：`gcd(a, b) = 1` 時 `φ(ab) = φ(a)·φ(b)`（中國餘數定理：模 ab 的數一對一對應到「模 a 的數, 模 b 的數」，互質也是一一對應）。

合起來，`n = p1^e1 · p2^e2 · …`：

```
φ(n) = n × (1 − 1/p1) × (1 − 1/p2) × …
```

例如 `φ(12) = 12 × (1 − 1/2) × (1 − 1/3) = 4`（1、5、7、11）。

直觀理解：先拿全部 n 個，每個質因數 p 會「淘汰」 1/p 的數；互質的條件是同時沒被任何一個淘汰。

```python
def phi(n):
    result = n
    p = 2
    while p * p <= n:
        if n % p == 0:
            while n % p == 0:
                n //= p
            result -= result // p        # result *= (1 - 1/p)，用整數運算
        p += 1
    if n > 1:
        result -= result // n
    return result
```

```cpp
long long phi(long long n) {
    long long result = n;
    for (long long p = 2; p * p <= n; p++) {
        if (n % p) continue;
        while (n % p == 0) n /= p;
        result -= result / p;
    }
    if (n > 1) result -= result / n;
    return result;
}
```

`result -= result // p` 必定整除：此時 `result` 還含有因數 `p`。

## 2. 以篩法計算 1..n 的 φ

和埃氏篩一樣：對每個質數 `p`，把它的所有倍數乘上 `(1 − 1/p)`。

```python
def phi_sieve(n):
    phi = list(range(n + 1))
    for p in range(2, n + 1):
        if phi[p] == p:                  # 還沒被改過，p 是質數
            for m in range(p, n + 1, p):
                phi[m] -= phi[m] // p
    return phi
```

O(n log log n)。也可以在[線性篩](/articles/12/03_prime)裡同時算：`p` 整除 `i` 時 `φ(i·p) = φ(i)·p`，否則 `φ(i·p) = φ(i)·(p − 1)`。

## 3. 歐拉定理

`gcd(a, n) = 1` 時：

```
a^φ(n) ≡ 1 (mod n)
```

[費馬小定理](/articles/12/04_fast_power)是 `n` 為質數的特例（`φ(p) = p − 1`）。

**理由**：和 `n` 互質的 `φ(n)` 個數 `r1, r2, …`，每個乘上 `a` 之後（mod n）只是重新排列（因為 `a` 有反元素，乘法是一對一的）。所以 `∏(a·ri) ≡ ∏ri`，也就是 `a^φ(n) · ∏ri ≡ ∏ri`，兩邊消去 `∏ri`（它和 n 互質）就得到結論。

**用途**：

- 模反元素：`a⁻¹ ≡ a^(φ(n) − 1) (mod n)`，模數不是質數也能用。
- **指數降冪**：`gcd(a, n) = 1` 時，`a^b ≡ a^(b mod φ(n)) (mod n)`。指數非常大時先對 `φ(n)` 取餘數。

### 例題 1：[372. Super Pow](https://leetcode.com/problems/super-pow/)（另一種解法）

`1337 = 7 × 191`，`φ(1337) = 6 × 190 = 1140`。指數 `b` 先對 1140 取餘數。但 `a` 可能和 1337 不互質（例如 `a = 7`），這時要用**擴展歐拉定理**：當 `b ≥ φ(n)`，`a^b ≡ a^(b mod φ(n) + φ(n)) (mod n)`，對任何 `a` 都成立。

```python
def super_pow_euler(a, b):
    n, ph = 1337, 1140
    e, big = 0, False
    for d in b:
        e = e * 10 + d
        if e >= ph:
            big = True
        e %= ph
    if big:
        e += ph
    return pow(a, e, n)
```

## 4. gcd 求和

一個常用的恆等式：

```
Σ (d | n) φ(d) = n
```

理由：把 `1..n` 依照 `gcd(k, n) = g` 分組。`gcd(k, n) = g` ⇔ `k = g·j`、`gcd(j, n/g) = 1`，所以這一組有 `φ(n/g)` 個。所有組加起來是 n。

由此可以快速計算 `Σ_{k=1}^{n} gcd(k, n)`：gcd 等於 g 的有 `φ(n/g)` 個，

```
Σ gcd(k, n) = Σ (g | n) g × φ(n/g)
```

```python
def gcd_sum(n):
    total = 0
    d = 1
    while d * d <= n:
        if n % d == 0:
            total += d * phi(n // d)
            if d != n // d:
                total += (n // d) * phi(d)
        d += 1
    return total
```

### 例題 2：數不能約分的分數

分母 ≤ n 的最簡真分數（`0 < a/b < 1`）有幾個？分母為 `b` 的最簡真分數有 `φ(b)` 個，答案 `Σ_{b=2}^{n} φ(b)`，用篩法一次算出。（[1447. Simplified Fractions](https://leetcode.com/problems/simplified-fractions/) 要求列出它們，數量就是這個值。）

```python
def count_simplified_fractions(n):
    if n < 2:
        return 0
    return sum(phi_sieve(n)[2:])
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 單一 φ(n) | O(√n) | O(1) |
| 以篩法計算 1..n | O(n log log n) | O(n) |

## 6. 常見錯誤

1. **`result *= (1 − 1/p)` 用浮點數**：誤差；用 `result -= result // p`。
2. **φ(1) = 1**，不是 0。
3. **指數降冪忘了互質的條件**：不互質時要用 `b mod φ(n) + φ(n)` 的擴展版本（且 `b ≥ φ(n)`）。
4. **分解完忘了剩下的大質因數**。

## 練習

- [372](https://leetcode.com/problems/super-pow/)、[1447](https://leetcode.com/problems/simplified-fractions/)（本篇例題）
- 自己驗證：對 1..100 的每個 n，`phi(n)` 和暴力數 gcd = 1 的個數相同

下一篇：[12-6 擴展歐幾里得與中國餘數定理](/articles/12/06_extended_euclidean)。
