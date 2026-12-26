---
title: 12-3. 質數：判定、篩法與質因數分解
order: 3
description: 試除到 √n 的理由、埃氏篩為什麼從 p² 開始、線性篩如何讓每個合數只被劃一次、用最小質因數表快速分解，以及常見的質數題型
tags:
  - 數論
  - 質數
  - 篩法
  - 質因數分解
date: '2026-12-06'
draft: false
---

# 質數：判定、篩法與質因數分解

**質數**是大於 1、只能被 1 和自己整除的整數。1 不是質數，2 是唯一的偶質數。

| 要做的事 | 方法 | 時間 |
| --- | --- | --- |
| 判斷一個數 | 試除到 √n | O(√n) |
| 找出 1..n 所有質數 | 埃氏篩 | O(n log log n) |
| 同上，順便得到最小質因數 | 線性篩 | O(n) |
| 分解一個數 | 試除到 √n | O(√n) |
| 分解很多個 ≤ n 的數 | 最小質因數表 | 每個 O(log n) |

## 1. 判斷一個數是不是質數

如果 `n = a × b` 且 `a ≤ b`，那 `a × a ≤ a × b = n`，所以 `a ≤ √n`。也就是說：**合數一定有一個 ≤ √n 的因數**，只要試到 √n 就夠了。

```python
def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:                   # 用 i * i <= n，避免浮點數 sqrt 的誤差
        if n % i == 0:
            return False
        i += 1
    return True
```

```cpp
bool isPrime(long long n) {
    if (n < 2) return false;
    for (long long i = 2; i * i <= n; i++)
        if (n % i == 0) return false;
    return true;
}
```

## 2. 埃拉托斯特尼篩法

要找出 `1..n` 的所有質數，逐一判斷要 O(n√n)。篩法反過來：每找到一個質數，就把它的倍數全部劃掉。

<array-viz data-id="sieve"></array-viz>

兩個重點：

1. **從 `p²` 開始劃**：`p` 的倍數 `k·p`（`k < p`）有更小的因數 `k`，早就被 `k` 的質因數劃掉了。
2. **外層只要跑到 `√n`**：超過 √n 的數如果是合數，一定有 ≤ √n 的質因數，已經被劃掉了。

```python
def sieve(n):
    """回傳長度 n + 1 的陣列，is_prime[i] 表示 i 是不是質數。"""
    is_prime = [True] * (n + 1)
    is_prime[0] = False
    if n >= 1:
        is_prime[1] = False
    p = 2
    while p * p <= n:
        if is_prime[p]:
            for m in range(p * p, n + 1, p):
                is_prime[m] = False
        p += 1
    return is_prime
```

```cpp
vector<bool> sieve(int n) {
    vector<bool> isPrime(n + 1, true);
    isPrime[0] = false;
    if (n >= 1) isPrime[1] = false;
    for (long long p = 2; p * p <= n; p++)
        if (isPrime[p])
            for (long long m = p * p; m <= n; m += p) isPrime[m] = false;
    return isPrime;
}
```

時間是 `n/2 + n/3 + n/5 + …` = O(n log log n)，實際上幾乎是線性。

### 例題 1：[204. Count Primes](https://leetcode.com/problems/count-primes/)

小於 `n` 的質數有幾個？注意是**小於**，所以篩到 `n − 1`。

```python
def count_primes(n):
    if n < 3:
        return 0
    return sum(sieve(n - 1))
```

## 3. 線性篩（歐拉篩）

埃氏篩裡，12 會被 2 劃一次、被 3 劃一次。**線性篩**讓每個合數只被它的**最小質因數**劃掉，所以是 O(n)，還順便得到每個數的最小質因數 `spf`。

做法：對每個 `i`，用已知的質數 `p` 去劃 `i × p`，而且只在 `p ≤ spf[i]` 時劃（這樣 `p` 一定是 `i × p` 的最小質因數）。

```python
def linear_sieve(n):
    spf = [0] * (n + 1)                 # spf[x] = x 的最小質因數
    primes = []
    for i in range(2, n + 1):
        if spf[i] == 0:                 # 沒被劃過，是質數
            spf[i] = i
            primes.append(i)
        for p in primes:
            if p > spf[i] or i * p > n:
                break
            spf[i * p] = p
    return primes, spf
```

為什麼每個合數 `x` 只被劃一次？設 `x` 的最小質因數是 `q`、`x = q × i`。那 `q ≤ spf[i]`，所以處理到 `i` 時會用 `q` 劃到 `x`；其他的分法 `x = p × j`（`p > q`）時，`j` 含有 `q`，`spf[j] ≤ q < p`，迴圈在 `p` 之前就停了。

## 4. 質因數分解

### 試除法

從 2 開始，能整除就一直除。除完之後如果剩下的數 > 1，它本身就是一個質因數（而且只會有一個 > √n 的質因數）。

```python
def factorize(n):
    """回傳 [(質數, 次方), ...]，由小到大。"""
    factors = []
    p = 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            factors.append((p, e))
        p += 1
    if n > 1:
        factors.append((n, 1))
    return factors
```

```cpp
vector<pair<long long, int>> factorize(long long n) {
    vector<pair<long long, int>> f;
    for (long long p = 2; p * p <= n; p++) {
        if (n % p) continue;
        int e = 0;
        while (n % p == 0) n /= p, e++;
        f.push_back({p, e});
    }
    if (n > 1) f.push_back({n, 1});
    return f;
}
```

### 用最小質因數表

要分解很多個數時，先做一次線性篩得到 `spf`，之後每次除以 `spf[x]`，最多 log x 步。

```python
def factorize_with_spf(x, spf):
    factors = []
    while x > 1:
        p = spf[x]
        e = 0
        while x % p == 0:
            x //= p
            e += 1
        factors.append((p, e))
    return factors
```

### 由分解得到的資訊

`n = p1^e1 × p2^e2 × …`：

- **因數個數** = `(e1 + 1)(e2 + 1)…`：每個質數可以選 0..ei 次。
- **因數總和** = `(1 + p1 + … + p1^e1)(1 + p2 + … )…`。

```python
def count_divisors(n):
    result = 1
    for _, e in factorize(n):
        result *= e + 1
    return result
```

## 5. 例題

### 例題 2：[2521. Distinct Prime Factors of Product of Array](https://leetcode.com/problems/distinct-prime-factors-of-product-of-array/)

陣列乘積有幾種不同的質因數？乘積的質因數就是各個數質因數的聯集，不必真的乘起來。

```python
def distinct_prime_factors(nums):
    seen = set()
    for x in nums:
        for p, _ in factorize(x):
            seen.add(p)
    return len(seen)
```

### 例題 3：[2523. Closest Prime Numbers in Range](https://leetcode.com/problems/closest-prime-numbers-in-range/)

`[left, right]` 裡相差最小的兩個相鄰質數（差相同取較小的一對），沒有就回傳 `[-1, -1]`。

```python
def closest_primes(left, right):
    is_prime = sieve(right)
    primes = [x for x in range(left, right + 1) if is_prime[x]]
    best = [-1, -1]
    for a, b in zip(primes, primes[1:]):
        if best[0] == -1 or b - a < best[1] - best[0]:
            best = [a, b]
    return best
```

### 例題 4：[263. Ugly Number](https://leetcode.com/problems/ugly-number/)

質因數只有 2、3、5 的正整數叫醜數。把 2、3、5 除乾淨，看剩下的是不是 1。

```python
def is_ugly(n):
    if n <= 0:
        return False
    for p in (2, 3, 5):
        while n % p == 0:
            n //= p
    return n == 1
```

### 例題 5：[952. Largest Component Size by Common Factor](https://leetcode.com/problems/largest-component-size-by-common-factor/)

有公因數 > 1 的兩個數之間連邊，求最大連通塊。兩兩比較是 O(n²)；改成**把每個數和它的質因數合併**，有共同質因數的數自然會在同一塊。這是[並查集](/articles/11/04_union_find)加上質因數分解的組合。

```python
from collections import Counter


def largest_component_size(nums):
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    for x in nums:
        for p, _ in factorize(x):
            union(('n', x), ('p', p))
        find(('n', x))
    return max(Counter(find(('n', x)) for x in nums).values())
```

## 6. 常見錯誤

1. **把 1 當成質數**，或 `n = 0、1` 時陣列越界。
2. **用 `int(n ** 0.5)` 當上界**：大數時浮點誤差可能少算一個；用 `i * i <= n`。
3. **分解完忘了最後剩下的大質因數**（`if n > 1`）。
4. **C++ 的 `p * p` 溢位**：用 `long long`。
5. **篩法開的陣列不夠大**：題目說「小於 n」或「≤ n」要看清楚。

## 練習

- [204](https://leetcode.com/problems/count-primes/)、[2521](https://leetcode.com/problems/distinct-prime-factors-of-product-of-array/)、[2523](https://leetcode.com/problems/closest-prime-numbers-in-range/)、[263](https://leetcode.com/problems/ugly-number/)、[952](https://leetcode.com/problems/largest-component-size-by-common-factor/)（本篇例題）
- [264. Ugly Number II](https://leetcode.com/problems/ugly-number-ii/)：三指標產生醜數
- [1175. Prime Arrangements](https://leetcode.com/problems/prime-arrangements/)：篩法 + 階乘取餘數
- 技巧課程：[篩法](/patterns/math-sieve)

下一篇：[12-4 快速冪](/articles/12/04_fast_power)。
