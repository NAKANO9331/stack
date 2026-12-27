---
title: 09-1. 位元運算子與 XOR 的性質
order: 1
description: 六種位元運算子與優先順序；取得、設定、清除與切換指定位元；以 XOR 的抵銷性質求只出現一次的數字與缺少的數字
tags:
  - 位元運算
  - XOR
  - 基礎
date: '2026-12-06'
draft: false
---

# 位元運算子與 XOR 的性質

## 1. 六個運算子

| 運算子 | 名稱 | 每一位的規則 | 例子（`a = 1100₂`、`b = 1010₂`） |
|---|---|---|---|
| `a & b` | AND | 兩個都是 1 才是 1 | `1000₂` |
| `a \| b` | OR | 有一個是 1 就是 1 | `1110₂` |
| `a ^ b` | XOR | 不一樣才是 1 | `0110₂` |
| `~a` | NOT | 每一位反轉 | `−13`（二補數） |
| `a << k` | 左移 | 往左移 k 位，右邊補 0 | 等於 `a × 2^k` |
| `a >> k` | 右移 | 往右移 k 位 | 等於 `a // 2^k`（向下取整） |

<array-viz data-id="bit-ops"></array-viz>

**優先順序陷阱**：兩種語言的規則**不一樣**，而且都和直覺不同：

- C++：`&`、`|`、`^` 比 `==` **低**，所以 `x & 1 == 0` 是 `x & (1 == 0)`，永遠是 0。
- Python：`&`、`|`、`^` 比 `==` 高，所以 `x & 1 == 0` 恰好是 `(x & 1) == 0`——但換到 C++ 就錯了。
- 兩種語言的移位都比加減法**低**：`1 << 2 + 1` 是 `1 << 3 = 8`，不是 5。

```python
x = 6
is_even = (x & 1) == 0      # 加括號，兩種語言都對
shift = 1 << 2 + 1          # 8：加法先算
```

規則簡單：**位元運算一律加括號**。

## 2. 指定位元的四種操作

```python
def get_bit(x, i):
    return x >> i & 1


def set_bit(x, i):
    return x | (1 << i)


def clear_bit(x, i):
    return x & ~(1 << i)


def toggle_bit(x, i):
    return x ^ (1 << i)


def lowbit(x):
    """最低位的 1 代表的值（例如 12 = 1100₂ → 4）。"""
    return x & -x


def drop_lowest(x):
    """把最低位的 1 變成 0。"""
    return x & (x - 1)
```

`x & (x − 1)` 的原理：`x − 1` 會把最低位的 1 變成 0，並把它右邊所有的 0 變成 1；和 `x` 做 AND，那些位全部變成 0。

### 例題 1：[231. Power of Two](https://leetcode.com/problems/power-of-two/)

2 的冪次在二進位中**恰好只有一個 1**，所以 `x & (x − 1) == 0`（而且 `x > 0`）。

```python
def is_power_of_two(n):
    return n > 0 and n & (n - 1) == 0
```

### 例題 2：[191. Number of 1 Bits](https://leetcode.com/problems/number-of-1-bits/)

數一個數的二進位有幾個 1。反覆消掉最低位的 1，消幾次就有幾個（Brian Kernighan 演算法）。

```python
def hamming_weight(n):
    count = 0
    while n:
        n &= n - 1
        count += 1
    return count
```

C++ 版本：

```cpp
int hammingWeight(unsigned int n) {
    int count = 0;
    while (n) {
        n &= n - 1;
        count++;
    }
    return count;
}
```

### 例題 3：[338. Counting Bits](https://leetcode.com/problems/counting-bits/)

`0 … n` 每個數有幾個 1。`i` 的 1 的個數 = `i >> 1` 的個數 + 最低位：`bits[i] = bits[i >> 1] + (i & 1)`。O(n)。

```python
def count_bits(n):
    bits = [0] * (n + 1)
    for i in range(1, n + 1):
        bits[i] = bits[i >> 1] + (i & 1)
    return bits
```

## 3. XOR 的性質

| 性質 | 意義 |
|---|---|
| `a ^ 0 = a` | 0 是單位元 |
| `a ^ a = 0` | **自己抵銷自己** |
| 交換律、結合律 | 順序無所謂 |

所以一串數字全部 XOR 起來，**出現偶數次的都會抵銷**，只剩出現奇數次的。

### 例題 4：[136. Single Number](https://leetcode.com/problems/single-number/)

每個數都出現兩次，只有一個出現一次，找出它。O(n) 時間、O(1) 空間。

```python
from functools import reduce
from operator import xor


def single_number(nums):
    return reduce(xor, nums, 0)
```

### 例題 5：[268. Missing Number](https://leetcode.com/problems/missing-number/)

`0 … n` 中少了一個數（陣列長度 `n`）。把 `0 … n` 和陣列全部 XOR 起來，出現兩次的都抵銷，剩下的就是缺的。

```python
def missing_number(nums):
    x = len(nums)
    for i, v in enumerate(nums):
        x ^= i ^ v
    return x
```

### 例題 6：[461. Hamming Distance](https://leetcode.com/problems/hamming-distance/)

兩個數有幾個位元不同？`x ^ y` 的 1 就是不同的位，再數 1 的個數。

```python
def hamming_distance(x, y):
    return hamming_weight(x ^ y)
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 單一位元操作 | O(1) | O(1) |
| 以 XOR 掃描陣列 | O(n) | O(1) |

## 5. 常見錯誤

1. **沒加括號**：`x & 1 == 0` 在 C++ 是 `x & (1 == 0)`。
2. **對負數做右移期待補 0**：Python 和多數 C++ 實作會補 1（算術右移）。要邏輯右移，先轉成無號數。
3. **`1 << 31` 在 C++ 的 `int` 溢位**：用 `1LL << 31` 或 `1u << 31`。
4. **Python 的 `~x` 不是「反轉 32 位」**：它是 `−x − 1`；要 32 位反轉用 `x ^ 0xFFFFFFFF`。
5. **XOR 找單一數字用在「出現三次」的題目**：抵銷只對偶數次有效，見[下一篇](/articles/09/02_advanced_bitwise)。

## 練習

- [231](https://leetcode.com/problems/power-of-two/)、[191](https://leetcode.com/problems/number-of-1-bits/)、[338](https://leetcode.com/problems/counting-bits/)、[136](https://leetcode.com/problems/single-number/)、[268](https://leetcode.com/problems/missing-number/)、[461](https://leetcode.com/problems/hamming-distance/)（本篇例題）
- [389. Find the Difference](https://leetcode.com/problems/find-the-difference/)：字元的 XOR
- 技巧課程：[位元基礎](/patterns/bit-basic)、[XOR 技巧](/patterns/bit-xor)

下一篇：[09-2 子集合列舉與逐位計算](/articles/09/02_advanced_bitwise)。
