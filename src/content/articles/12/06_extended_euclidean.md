---
title: 12-6. 擴展歐幾里得與中國餘數定理 (*)
order: 6
description: 求 a·x + b·y = gcd(a, b) 的整數解，並用於線性同餘方程、任意模數的反元素與合併多個同餘條件
tags:
  - 數論
  - 擴展歐幾里得
  - 中國餘數定理
  - 線性同餘方程
date: '2026-12-06'
draft: false
---

# 擴展歐幾里得與中國餘數定理 (*)

[貝祖定理](/articles/12/02_gcd_lcm)說 `a·x + b·y = gcd(a, b)` 必定有整數解。**擴展歐幾里得演算法**把 `x`、`y` 找出來。

## 1. 演算法

輾轉相除的最後一步是 `gcd(g, 0) = g`，解是 `x = 1, y = 0`。往回推：假設已經知道

```
b·x' + (a mod b)·y' = g
```

把 `a mod b = a − ⌊a/b⌋·b` 代進去整理：

```
a·y' + b·(x' − ⌊a/b⌋·y') = g
```

所以 `x = y'`、`y = x' − ⌊a/b⌋·y'`。

```python
def ext_gcd(a, b):
    """回傳 (g, x, y)，滿足 a*x + b*y == g == gcd(a, b)。"""
    if b == 0:
        return a, 1, 0
    g, x1, y1 = ext_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1
```

迭代版（避免遞迴深度問題）：

```python
def ext_gcd_iter(a, b):
    x0, y0, x1, y1 = 1, 0, 0, 1          # a = 原a·x0 + 原b·y0，b = 原a·x1 + 原b·y1
    while b:
        q = a // b
        a, b = b, a - q * b
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    return a, x0, y0
```

```cpp
long long extGcd(long long a, long long b, long long &x, long long &y) {
    if (b == 0) {
        x = 1;
        y = 0;
        return a;
    }
    long long x1, y1;
    long long g = extGcd(b, a % b, x1, y1);
    x = y1;
    y = x1 - (a / b) * y1;
    return g;
}
```

以 `a = 240, b = 46` 為例：

| a | b | ⌊a/b⌋ | x | y |
| --- | --- | --- | --- | --- |
| 240 | 46 | 5 | −9 | 47 |
| 46 | 10 | 4 | 2 | −9 |
| 10 | 6 | 1 | −1 | 2 |
| 6 | 4 | 1 | 1 | −1 |
| 4 | 2 | 2 | 0 | 1 |
| 2 | 0 | – | 1 | 0 |

從下往上算：`240 × (−9) + 46 × 47 = −2160 + 2162 = 2 = gcd`。

## 2. 通解

找到一組 `(x0, y0)` 之後，所有解是：

```
x = x0 + k·(b/g),  y = y0 − k·(a/g)   （k 是任意整數）
```

（`a·(b/g)·k − b·(a/g)·k = 0`，加上去不影響等式。）要最小非負 `x`：`x = x0 mod (b/g)`。

## 3. 線性同餘方程 a·x ≡ c (mod m)

等價於 `a·x + m·y = c`。由貝祖定理：

- **有解 ⇔ `g = gcd(a, m)` 整除 `c`**。
- 解：先解 `a·x0 + m·y0 = g`，再乘上 `c/g`；解在模 `m/g` 下唯一。

```python
def solve_linear_congruence(a, c, m):
    """解 a*x ≡ c (mod m)。回傳 (x, step)：所有解是 x + k*step；無解回傳 None。"""
    g, x, _ = ext_gcd(a % m, m)
    if c % g:
        return None
    step = m // g
    return (x * (c // g)) % step, step
```

### 任意模數的反元素

`a·x ≡ 1 (mod m)`，要求 `gcd(a, m) = 1`。比費馬小定理更通用（m 不必是質數）。

```python
def mod_inverse_any(a, m):
    g, x, _ = ext_gcd(a % m, m)
    if g != 1:
        return None
    return x % m
```

```cpp
long long extGcd(long long a, long long b, long long &x, long long &y);   // 上面的擴展歐幾里得

long long modInverse(long long a, long long m) {
    long long x, y;
    long long g = extGcd(((a % m) + m) % m, m, x, y);
    if (g != 1) return -1;
    return ((x % m) + m) % m;
}
```

## 4. 中國餘數定理

一個數除以 3 餘 2、除以 5 餘 3、除以 7 餘 2，這個數是多少？

**中國餘數定理（CRT）**：模數兩兩互質時，方程組

```
x ≡ r1 (mod m1)
x ≡ r2 (mod m2)
...
```

在模 `M = m1·m2·…` 下恰有一個解。

實作上**兩兩合併**最好寫，而且模數不互質也能處理：

`x ≡ r1 (mod m1)` 表示 `x = r1 + m1·t`。代入第二條：`m1·t ≡ r2 − r1 (mod m2)`，這是一個線性同餘方程。解出 `t` 之後，合併成 `x ≡ r (mod lcm(m1, m2))`。

```python
from math import gcd


def crt(remainders, moduli):
    """回傳 (r, M)：x ≡ r (mod M) 是所有解；無解回傳 None。"""
    r, M = 0, 1
    for ri, mi in zip(remainders, moduli):
        sol = solve_linear_congruence(M, ri - r, mi)
        if sol is None:
            return None
        t, _ = sol
        new_M = M // gcd(M, mi) * mi
        r = (r + M * t) % new_M
        M = new_M
    return r, M
```

上面的例子：`crt([2, 3, 2], [3, 5, 7])` = `(23, 105)`。

C++ 合併時 `M * t` 可能溢位，必要時用 `__int128`。

## 5. 例題

### 例題 1：[365. Water and Jug Problem](https://leetcode.com/problems/water-and-jug-problem/) 的具體操作

[12-2](/articles/12/02_gcd_lcm) 只判斷能不能量出。用擴展歐幾里得可以知道「裝滿 x 幾次、倒掉 y 幾次」：`x·a + y·b = target`。

```python
def jug_plan(x, y, target):
    g, a, b = ext_gcd(x, y)
    if target > x + y or target % g:
        return None
    k = target // g
    return a * k, b * k                 # 正數 = 裝滿次數，負數 = 倒掉次數
```

### 例題 2：輪流出現的週期

兩個訊號燈，A 在第 `r1, r1 + m1, r1 + 2m1, …` 秒亮，B 在第 `r2, r2 + m2, …` 秒亮。第一次同時亮是第幾秒？就是 `crt([r1, r2], [m1, m2])` 的最小非負解（`m1`、`m2` 不互質時可能無解）。

```python
def first_common_time(r1, m1, r2, m2):
    res = crt([r1, r2], [m1, m2])
    if res is None:
        return -1
    r, M = res
    start = max(r1, r2)
    if r < start:                       # 兩個序列都要從各自的起點開始
        r += (start - r + M - 1) // M * M
    return r
```

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 擴展歐幾里得 | O(log min(a, b)) | O(log min(a, b)) |
| 中國餘數定理（k 個條件、模數上界 M） | O(k log M) | O(log M) |

## 7. 常見錯誤

1. **`x` 可能是負的**：取 `x % m` 變成非負（C++ 要 `((x % m) + m) % m`）。
2. **線性同餘方程沒檢查 `c % g`**。
3. **解的週期是 `m / g`，不是 `m`**。
4. **CRT 合併時溢位**（C++）。
5. **Python 遞迴太深**：`ext_gcd` 的深度是 O(log)，通常沒問題；迭代版更保險。

## 練習

- 驗證：隨機 `a, b`，檢查 `a*x + b*y == gcd(a, b)`
- 「韓信點兵」：`x ≡ 2 (mod 3), x ≡ 3 (mod 5), x ≡ 2 (mod 7)` → 23
- [365](https://leetcode.com/problems/water-and-jug-problem/)

下一篇：[12-7 莫比烏斯函數、分段篩與 Miller-Rabin](/articles/12/07_advanced_topics)。
