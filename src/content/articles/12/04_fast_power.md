---
title: 12-4. 快速冪與模反元素
order: 4
description: 以二進位分解在 O(log n) 內計算冪次、以費馬小定理求模反元素與組合數，並以矩陣快速冪加速線性遞推
tags:
  - 數論
  - 快速冪
  - 模反元素
  - 矩陣快速冪
date: '2026-12-06'
draft: false
---

# 快速冪與模反元素

## 1. 快速冪

`a^n` 逐一乘要 n 次。把 `n` 寫成二進位，例如 `13 = 1101₂ = 8 + 4 + 1`：

```
a^13 = a^8 × a^4 × a^1
```

而 `a, a², a⁴, a⁸, …` 每一個都是前一個平方，只要 log n 次。所以：從低位往高位看 `n` 的每一位，`base` 每次平方；這一位是 1 就把 `base` 乘進答案。

| n 的位 | base | 這一位 | result |
| --- | --- | --- | --- |
| 2⁰ | a | 1 | a |
| 2¹ | a² | 0 | a |
| 2² | a⁴ | 1 | a⁵ |
| 2³ | a⁸ | 1 | a¹³ |

```python
def power_mod(a, n, m):
    result = 1 % m                      # m = 1 時答案是 0
    a %= m
    while n > 0:
        if n & 1:
            result = result * a % m
        a = a * a % m
        n >>= 1
    return result
```

```cpp
long long powerMod(long long a, long long n, long long m) {
    long long result = 1 % m;
    a %= m;
    if (a < 0) a += m;
    while (n > 0) {
        if (n & 1) result = result * a % m;
        a = a * a % m;
        n >>= 1;
    }
    return result;
}
```

Python 內建 `pow(a, n, m)` 就是快速冪。C++ 裡 `m` 最大到約 3×10⁹ 時 `a * a` 才不會溢位 `long long`；更大的模數要用 `__int128`。

### 例題 1：[50. Pow(x, n)](https://leetcode.com/problems/powx-n/)

浮點數、`n` 可能是負的：算 `x^|n|`，負數再取倒數。

```python
def my_pow(x, n):
    if n < 0:
        x, n = 1 / x, -n
    result = 1.0
    while n:
        if n & 1:
            result *= x
        x *= x
        n >>= 1
    return result
```

C++ 要注意 `n = INT_MIN` 時 `-n` 溢位，先轉成 `long long`。

### 例題 2：[372. Super Pow](https://leetcode.com/problems/super-pow/)

`a^b mod 1337`，`b` 是一個用陣列表示的超大數。從高位到低位處理：`a^(10x + d) = (a^x)^10 × a^d`。

```python
def super_pow(a, b):
    result = 1
    for d in b:
        result = pow(result, 10, 1337) * pow(a, d, 1337) % 1337
    return result
```

### 例題 3：[1922. Count Good Numbers](https://leetcode.com/problems/count-good-numbers/)

長度 `n` 的數字串，偶數位置放偶數（5 種：0 2 4 6 8）、奇數位置放質數（4 種：2 3 5 7）。答案 `5^⌈n/2⌉ × 4^⌊n/2⌋`，`n` 到 10¹⁵ 必須用快速冪。

```python
def count_good_numbers(n):
    MOD = 10**9 + 7
    return pow(5, (n + 1) // 2, MOD) * pow(4, n // 2, MOD) % MOD
```

## 2. 模反元素

[12-1](/articles/12/01_modular_arithmetic) 提到除法不能直接取餘數。如果 `a × x ≡ 1 (mod m)`，就說 `x` 是 `a` 的**模反元素**，記作 `a⁻¹`，這時「除以 `a`」就可以換成「乘以 `a⁻¹`」。

**存在條件**：`gcd(a, m) = 1`。

### 費馬小定理

`p` 是質數、`a` 不是 `p` 的倍數時：`a^(p−1) ≡ 1 (mod p)`。兩邊除以 `a`：

```
a⁻¹ ≡ a^(p−2) (mod p)
```

`10⁹ + 7` 和 `998244353` 都是質數，這就是競賽題愛用它們的原因。

```python
def mod_inverse(a, p):
    """p 必須是質數，a 不能是 p 的倍數。"""
    return pow(a, p - 2, p)
```

Python 3.8+ 也可以用 `pow(a, -1, m)`，對任何 `gcd(a, m) = 1` 的 `m` 都有效。模數不是質數時，要用[擴展歐幾里得](/articles/12/06_extended_euclidean)。

### 組合數取餘數

`C(n, k) = n! / (k! (n−k)!)`。先算好階乘和階乘的反元素，之後每次查詢 O(1)。反元素表可以只用一次快速冪：先算 `inv_fact[n] = fact[n]^(p−2)`，再利用 `inv_fact[i − 1] = inv_fact[i] × i` 往回推。

```python
class Comb:
    def __init__(self, n, mod=10**9 + 7):
        self.mod = mod
        self.fact = [1] * (n + 1)
        for i in range(1, n + 1):
            self.fact[i] = self.fact[i - 1] * i % mod
        self.inv_fact = [1] * (n + 1)
        self.inv_fact[n] = pow(self.fact[n], mod - 2, mod)
        for i in range(n, 0, -1):
            self.inv_fact[i - 1] = self.inv_fact[i] * i % mod

    def C(self, n, k):
        if k < 0 or k > n:
            return 0
        return self.fact[n] * self.inv_fact[k] % self.mod * self.inv_fact[n - k] % self.mod
```

```cpp
long long powerMod(long long a, long long n, long long m);   // 上面的快速冪

struct Comb {
    long long mod;
    vector<long long> fact, invFact;
    Comb(int n, long long mod = 1000000007) : mod(mod), fact(n + 1, 1), invFact(n + 1, 1) {
        for (int i = 1; i <= n; i++) fact[i] = fact[i - 1] * i % mod;
        invFact[n] = powerMod(fact[n], mod - 2, mod);
        for (int i = n; i > 0; i--) invFact[i - 1] = invFact[i] * i % mod;
    }
    long long C(int n, int k) const {
        if (k < 0 || k > n) return 0;
        return fact[n] * invFact[k] % mod * invFact[n - k] % mod;
    }
};
```

注意：這要求 `n < mod`，否則 `fact[n]` 會是 0。

### 例題 4：[62. Unique Paths](https://leetcode.com/problems/unique-paths/)（取餘數版）

`m × n` 網格從左上走到右下，只能往右或往下：總共 `m + n − 2` 步，選哪 `m − 1` 步往下，答案 `C(m + n − 2, m − 1)`。原題不取餘數、Python 可以直接 `math.comb`；在需要取餘數的變形題，就用上面的 `Comb`。

```python
def unique_paths_mod(m, n, mod=10**9 + 7):
    return Comb(m + n, mod).C(m + n - 2, m - 1)
```

## 3. 矩陣快速冪

快速冪只用到「乘法有結合律」，所以矩陣也可以。**線性遞推** `f(n) = c1·f(n−1) + c2·f(n−2) + …` 可以寫成「向量乘上固定矩陣」，第 n 項就是矩陣的 n 次方，O(k³ log n)。

費波那契：

```
[f(n+1)]   [1 1] [f(n)  ]
[f(n)  ] = [1 0] [f(n−1)]
```

所以 `[[1,1],[1,0]]^n = [[f(n+1), f(n)], [f(n), f(n−1)]]`。

```python
def mat_mul(A, B, mod):
    n, k, m = len(A), len(B), len(B[0])
    C = [[0] * m for _ in range(n)]
    for i in range(n):
        for t in range(k):
            if A[i][t]:
                a = A[i][t]
                for j in range(m):
                    C[i][j] = (C[i][j] + a * B[t][j]) % mod
    return C


def mat_pow(M, n, mod):
    size = len(M)
    result = [[int(i == j) for j in range(size)] for i in range(size)]   # 單位矩陣
    while n > 0:
        if n & 1:
            result = mat_mul(result, M, mod)
        M = mat_mul(M, M, mod)
        n >>= 1
    return result


def fib_mod(n, mod=10**9 + 7):
    return mat_pow([[1, 1], [1, 0]], n, mod)[0][1]
```

### 例題 5：[1137. N-th Tribonacci Number](https://leetcode.com/problems/n-th-tribonacci-number/)

`T(n) = T(n−1) + T(n−2) + T(n−3)`，`T0 = 0, T1 = 1, T2 = 1`。原題 `n ≤ 37` 用迴圈即可；`n` 很大時，用 3×3 矩陣：

```python
def tribonacci_mod(n, mod=10**9 + 7):
    if n < 3:
        return [0, 1, 1][n]
    M = [[1, 1, 1], [1, 0, 0], [0, 1, 0]]
    P = mat_pow(M, n - 2, mod)
    # [T(n), T(n-1), T(n-2)] = P × [T2, T1, T0]
    return (P[0][0] * 1 + P[0][1] * 1 + P[0][2] * 0) % mod
```

### 例題 6：[935. Knight Dialer](https://leetcode.com/problems/knight-dialer/)

騎士在電話鍵盤上跳 `n − 1` 次，能撥出幾種號碼？`dp[step][digit]` 是線性遞推，轉移矩陣是 10×10 的「能不能從 i 跳到 j」。`n` 不大時 O(10n) 的 DP 就夠，`n` 很大時換成矩陣快速冪。

```python
KNIGHT = {0: (4, 6), 1: (6, 8), 2: (7, 9), 3: (4, 8), 4: (0, 3, 9),
          5: (), 6: (0, 1, 7), 7: (2, 6), 8: (1, 3), 9: (2, 4)}


def knight_dialer(n, mod=10**9 + 7):
    M = [[0] * 10 for _ in range(10)]
    for i, nexts in KNIGHT.items():
        for j in nexts:
            M[j][i] = 1                 # 從 i 跳到 j
    P = mat_pow(M, n - 1, mod)
    return sum(sum(row) for row in P) % mod
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 快速冪 | O(log n) | O(1) |
| 模反元素（模數 m 為質數） | O(log m) | O(1) |
| 組合數 | 預處理 O(n)，查詢 O(1) | O(n) |
| 矩陣快速冪（k × k） | O(k³ log n) | O(k²) |

## 5. 常見錯誤

1. **`result` 初始化成 1 而不是 `1 % m`**：`m = 1` 時答案應該是 0。
2. **底數是負數**：先調成非負。
3. **用費馬求反元素，但模數不是質數**，或 `a` 是 `p` 的倍數（反元素不存在）。
4. **組合數的 `n ≥ mod`**：階乘會變成 0，要用 Lucas 定理。
5. **矩陣乘法的方向**：遞推向量放右邊時，`M[j][i]` 表示從 `i` 到 `j`，別寫反。

## 練習

- [50](https://leetcode.com/problems/powx-n/)、[372](https://leetcode.com/problems/super-pow/)、[1922](https://leetcode.com/problems/count-good-numbers/)、[1137](https://leetcode.com/problems/n-th-tribonacci-number/)、[935](https://leetcode.com/problems/knight-dialer/)（本篇例題）
- [509. Fibonacci Number](https://leetcode.com/problems/fibonacci-number/)：用矩陣快速冪寫一次
- [1220. Count Vowels Permutation](https://leetcode.com/problems/count-vowels-permutation/)：5×5 轉移矩陣

下一篇：[12-5 歐拉函數](/articles/12/05_euler_phi)。
