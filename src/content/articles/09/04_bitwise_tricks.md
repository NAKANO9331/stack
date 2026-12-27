---
title: 09-4. 典型位元技巧
order: 4
description: 反轉位元、判斷 4 的冪次、取最高位、求補數與不使用加號的加法；逐項說明原理與 Python 的固定寬度處理
tags:
  - 位元運算
  - 技巧
date: '2026-12-06'
draft: false
---

# 典型位元技巧

## 1. 清除最低位的 1

<array-viz data-id="kernighan"></array-viz>

`x & (x − 1)`：消掉最低位的 1。`x & −x`：只留下最低位的 1。這兩個是所有技巧的基礎（詳見 [09-1](/articles/09/01_bitwise_operations)）。

## 2. 反轉位元

### 例題 1：[190. Reverse Bits](https://leetcode.com/problems/reverse-bits/)

把 32 位元無號整數的位元順序反轉。逐位把 `n` 的最低位接到結果的最低位，結果左移、`n` 右移，做 32 次。

```python
def reverse_bits(n):
    result = 0
    for _ in range(32):
        result = (result << 1) | (n & 1)
        n >>= 1
    return result
```

C++ 版本：

```cpp
uint32_t reverseBits(uint32_t n) {
    uint32_t result = 0;
    for (int i = 0; i < 32; i++) {
        result = (result << 1) | (n & 1);
        n >>= 1;
    }
    return result;
}
```

## 3. 冪次判斷

### 例題 2：[342. Power of Four](https://leetcode.com/problems/power-of-four/)

4 的冪次 = 2 的冪次（只有一個 1），而且那個 1 在**偶數位**（第 0、2、4、… 位）。`0x55555555` = `0101…0101₂` 恰好是所有偶數位。

```python
def is_power_of_four(n):
    return n > 0 and n & (n - 1) == 0 and n & 0x55555555 != 0
```

## 4. 最高位

不小於 `x` 的最小 2 的冪次（例如 5 → 8，8 → 8）：

```python
def next_power_of_two(x):
    return 1 if x <= 1 else 1 << (x - 1).bit_length()
```

### 例題 3：[1009. Complement of Base 10 Integer](https://leetcode.com/problems/complement-of-base-10-integer/)

把 `n` 的二進位（不含前導 0）每一位反轉。做一個「和 `n` 一樣長、全部是 1」的遮罩，XOR 一下。

```python
def bitwise_complement(n):
    if n == 0:
        return 1
    mask = (1 << n.bit_length()) - 1
    return n ^ mask
```

## 5. 不使用加號的加法

### 例題 4：[371. Sum of Two Integers](https://leetcode.com/problems/sum-of-two-integers/)

不用 `+`、`−` 算 `a + b`。二進位加法：**不進位的和**是 `a ^ b`，**進位**是 `(a & b) << 1`。反覆把它們相加，直到沒有進位。

C++ 的 32 位元整數會自然地在溢位時繞回去，迴圈最多 32 次：

```cpp
int getSum(int a, int b) {
    while (b != 0) {
        unsigned carry = (unsigned)(a & b) << 1;     // 用 unsigned 避免左移負數的未定義行為
        a ^= b;
        b = (int)carry;
    }
    return a;
}
```

Python 的整數沒有寬度限制，負數的進位會一直往左傳、永遠停不下來。所以要**模擬 32 位元**：每一步都用遮罩截斷，最後再轉回有號數。

```python
def get_sum(a, b):
    MASK = 0xFFFFFFFF
    a, b = a & MASK, b & MASK
    while b:
        a, b = (a ^ b) & MASK, ((a & b) << 1) & MASK
    return a if a < 0x80000000 else ~(a ^ MASK)        # 最高位是 1 就是負數
```

最後一行：`~(a ^ MASK)` 等於 `a − 2³²`，把 32 位元的二補數轉回 Python 的負數。

## 6. 以 XOR 交換變數

```python
def xor_swap(a, b):
    a ^= b
    b ^= a                                   # b = b ^ (a ^ b) = a
    a ^= b                                   # a = (a ^ b) ^ a = b
    return a, b
```

只是個有趣的性質；實務上用 `a, b = b, a` 或 `std::swap`。注意如果 `a`、`b` 是**同一個記憶體位置**（例如 `x[i]`、`x[j]` 且 `i == j`），XOR 交換會把它變成 0。

## 7. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 固定寬度整數的所有操作 | O(1)，至多 w 次迭代 | O(1) |

`w` 為整數的位元數，通常為 32 或 64。

## 8. 常見錯誤

1. **Python 處理「32 位元」題目時沒有截斷**：負數的運算結果會和 C++ 不同，甚至無窮迴圈。
2. **C++ 左移負數**：未定義行為，先轉成 `unsigned`。
3. **0 的特殊情況**：`bit_length(0) = 0`、`__builtin_clz(0)` 未定義、`1009` 題 0 的補數是 1。
4. **把 `0x55555555` 寫成 `0xAAAAAAAA`**：後者是奇數位。

## 練習

- [190](https://leetcode.com/problems/reverse-bits/)、[342](https://leetcode.com/problems/power-of-four/)、[1009](https://leetcode.com/problems/complement-of-base-10-integer/)、[371](https://leetcode.com/problems/sum-of-two-integers/)（本篇例題）
- [693. Binary Number with Alternating Bits](https://leetcode.com/problems/binary-number-with-alternating-bits/)：`n ^ (n >> 1)` 應該全部是 1
- [29. Divide Two Integers](https://leetcode.com/problems/divide-two-integers/)：用移位做除法

下一篇：[09-5 SOS DP、指派計數與格雷碼](/articles/09/05_bit_dp)。
