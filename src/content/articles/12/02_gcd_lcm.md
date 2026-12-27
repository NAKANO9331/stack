---
title: 12-2. 最大公因數與最小公倍數
order: 2
description: 輾轉相除法的正確性與複雜度、最小公倍數、多個整數的 GCD、分數化簡，以及貝祖定理
tags:
  - 數論
  - GCD
  - LCM
  - 輾轉相除法
date: '2026-12-06'
draft: false
---

# 最大公因數與最小公倍數

- **最大公因數** `gcd(a, b)`：同時整除 `a` 和 `b` 的最大正整數。
- **最小公倍數** `lcm(a, b)`：同時是 `a` 和 `b` 倍數的最小正整數。

## 1. 輾轉相除法

```
gcd(a, b) = gcd(b, a mod b)，  gcd(a, 0) = a
```

<array-viz data-id="euclid"></array-viz>

**正確性**：`a mod b = a − q·b`。任何同時整除 `a`、`b` 的數，也整除 `a − q·b`；反過來，同時整除 `b` 和 `a − q·b` 的數，也整除 `a`。所以 `(a, b)` 和 `(b, a mod b)` 的公因數**完全相同**，最大公因數當然也相同。

**為什麼快？** 每兩步，較大的數至少減半（`a mod b < a / 2`：如果 `b ≤ a/2`，餘數 < b ≤ a/2；如果 `b > a/2`，餘數 = a − b < a/2）。所以是 `O(log min(a, b))`。

```python
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def lcm(a, b):
    return a // gcd(a, b) * b                # 先除後乘，避免中間值過大
```

Python 內建 `math.gcd`、`math.lcm`（3.9+）；C++17 有 `std::gcd`、`std::lcm`（`<numeric>`）。

```cpp
long long gcdLL(long long a, long long b) {
    while (b) {
        long long t = a % b;
        a = b;
        b = t;
    }
    return a;
}

long long lcmLL(long long a, long long b) { return a / gcdLL(a, b) * b; }
```

**gcd × lcm = a × b**（`a, b > 0`）：把兩個數分解成質因數，gcd 取每個質數較小的次方、lcm 取較大的次方，相乘就是全部的次方。

## 2. 多個整數

`gcd(a, b, c) = gcd(gcd(a, b), c)`，lcm 也一樣，從左到右累積即可。

### 例題 1：[1979. Find Greatest Common Divisor of Array](https://leetcode.com/problems/find-greatest-common-divisor-of-array/)

陣列最小值和最大值的 gcd。

```python
def find_gcd(nums):
    return gcd(min(nums), max(nums))
```

### 例題 2：[914. X of a Kind in a Deck of Cards](https://leetcode.com/problems/x-of-a-kind-in-a-deck-of-cards/)

能不能把牌分成若干組，每組 `X ≥ 2` 張、同一組的數字相同？每種數字的張數都要是 `X` 的倍數，所以 `X` 存在 ⇔ 所有張數的 gcd ≥ 2。

```python
from collections import Counter
from functools import reduce


def has_groups_size_x(deck):
    return reduce(gcd, Counter(deck).values()) >= 2
```

## 3. 分數化簡

### 例題 3：[592. Fraction Addition and Subtraction](https://leetcode.com/problems/fraction-addition-and-subtraction/)

計算像 `"-1/2+1/3"` 的分數運算式，以最簡分數回傳。`a/b + c/d = (a·d + c·b) / (b·d)`，每一步都用 gcd 約分。

```python
import re


def fraction_addition(expression):
    num, den = 0, 1
    for sign, a, b in re.findall(r'([+-]?)(\d+)/(\d+)', expression):
        a, b = int(a), int(b)
        if sign == '-':
            a = -a
        num, den = num * b + a * den, den * b
        g = gcd(abs(num), den)
        num, den = num // g, den // g
    return f'{num}/{den}'
```

## 4. 貝祖定理

**貝祖定理**：`a·x + b·y`（`x`、`y` 是任意整數）能組成的數，**恰好是 `gcd(a, b)` 的所有倍數**。推廣到多個數也一樣。

### 例題 4：[365. Water and Jug Problem](https://leetcode.com/problems/water-and-jug-problem/)

兩個容量 `x`、`y` 的水壺，能不能量出恰好 `target` 公升（兩個壺裡的水加起來）？可以裝滿、倒空、互倒。能量出的量都是 `x`、`y` 的整數組合，所以條件是：`target ≤ x + y` 而且 `target` 是 `gcd(x, y)` 的倍數。

```python
def can_measure_water(x, y, target):
    if target > x + y:
        return False
    return target % gcd(x, y) == 0
```

### 例題 5：[1250. Check If It Is a Good Array](https://leetcode.com/problems/check-if-it-is-a-good-array/)

能不能選一些數、乘上任意整數後加起來等於 1？由貝祖定理，⇔ 所有數的 gcd 是 1。

```python
def is_good_array(nums):
    return reduce(gcd, nums) == 1
```

找出具體的 `x`、`y` 需要[擴展歐幾里得演算法](/articles/12/06_extended_euclidean)。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| gcd(a, b) | O(log min(a, b)) | O(1) |
| n 個整數的 GCD（最大值 M） | O(n + log M) | O(1) |

## 6. 常見錯誤

1. **lcm 先乘後除**：`a * b` 可能溢位（C++）；先除再乘。
2. **gcd 遇到負數**：Python 的 `math.gcd` 回傳非負值，自己寫的版本對負數可能回傳負的，必要時取絕對值。
3. **gcd(0, 0)**：數學上沒有定義，程式通常回傳 0，要注意。
4. **分數沒有在每一步約分**：分子分母會變得很大。

## 練習

- [1979](https://leetcode.com/problems/find-greatest-common-divisor-of-array/)、[914](https://leetcode.com/problems/x-of-a-kind-in-a-deck-of-cards/)、[592](https://leetcode.com/problems/fraction-addition-and-subtraction/)、[365](https://leetcode.com/problems/water-and-jug-problem/)、[1250](https://leetcode.com/problems/check-if-it-is-a-good-array/)（本篇例題）
- [2447. Number of Subarrays With GCD Equal to K](https://leetcode.com/problems/number-of-subarrays-with-gcd-equal-to-k/)：固定左端，gcd 只會變小
- 技巧課程：[GCD](/patterns/math-gcd)

下一篇：[12-3 質數判定、篩法與質因數分解](/articles/12/03_prime)。
