---
title: 09-3. 內建位元函式與 bitset
order: 3
description: Python 與 C++ 的內建位元函式，以及以 bitset 或大整數平行計算子集合總和的可達性
tags:
  - 位元運算
  - bitset
  - popcount
  - 背包問題
date: '2026-12-06'
draft: false
---

# 內建位元函式與 bitset

## 1. 常用的內建函式

| 功能 | Python | C++（GCC／Clang） | C++20 `<bit>` |
|---|---|---|---|
| 1 的個數 | `x.bit_count()`（3.10+）或 `bin(x).count('1')` | `__builtin_popcount(x)`、`__builtin_popcountll(x)` | `std::popcount` |
| 二進位長度（最高位 +1） | `x.bit_length()` | `32 − __builtin_clz(x)`（`x > 0`） | `std::bit_width` |
| 最低位的 1 在第幾位 | `(x & −x).bit_length() − 1` | `__builtin_ctz(x)`（`x > 0`） | `std::countr_zero` |
| 最高位的 1 在第幾位 | `x.bit_length() − 1` | `31 − __builtin_clz(x)` | `std::bit_width(x) − 1` |

`__builtin_clz(0)`、`__builtin_ctz(0)` 是**未定義行為**，使用前要確認 `x != 0`。

```python
def popcount(x):
    return bin(x).count('1')


def highest_bit(x):
    """x > 0 時最高位的 1 在第幾位。"""
    return x.bit_length() - 1


def lowest_bit_index(x):
    """x > 0 時最低位的 1 在第幾位。"""
    return (x & -x).bit_length() - 1
```

```cpp
// snippet
unsigned x = 0b101100;
int ones = __builtin_popcount(x);      // 3
int low = __builtin_ctz(x);            // 2
int high = 31 - __builtin_clz(x);      // 5
```

## 2. std::bitset

`bitset<N>` 是固定長度 `N` 的位元陣列，支援 `&`、`|`、`^`、`<<`、`>>`、`count()`、`test(i)`、`set(i)`、`reset(i)`。對整個 bitset 的運算大約是 `N / 64` 個指令——比逐一處理快 64 倍。

```cpp
// snippet
bitset<8> b("10110");                  // 0001 0110
b.set(0);                              // 0001 0111
bool third = b.test(2);                // true
size_t cnt = b.count();                // 4
string str = b.to_string();            // "00010111"
```

Python 的整數本身就能當成任意長度的 bitset 用：`|`、`&`、`<<` 對大整數也是逐「字」（64 位元）處理的，同樣很快。

## 3. 應用：子集合總和的可達性

**問題**：給一些正整數，能組成哪些總和？

用一個 bitset（或大整數）`reach`，第 `s` 位是 1 代表「總和 `s` 可以組成」。一開始只有 `reach = 1`（總和 0）。每加入一個數 `x`，原本可以組成的每個 `s`，加上 `x` 也可以組成——就是把整個 `reach` **左移 `x` 位再 OR 回去**：

```
reach |= reach << x
```

一行做完一個物品的所有容量，這就是 [0-1 背包](/articles/10/03_knapsack_01)「能不能組成」的位元加速版。

### 例題 1：[416. Partition Equal Subset Sum](https://leetcode.com/problems/partition-equal-subset-sum/)

```python
def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False
    reach = 1
    for x in nums:
        reach |= reach << x
    return reach >> (total // 2) & 1 == 1
```

C++ 版本（總和上限 `100 × 200 = 20000`）：

```cpp
bool canPartition(const vector<int>& nums) {
    int total = accumulate(nums.begin(), nums.end(), 0);
    if (total % 2) return false;
    bitset<20001> reach;
    reach[0] = 1;
    for (int x : nums) reach |= reach << x;
    return reach[total / 2];
}
```

### 例題 2：[1981. Minimize the Difference Between Target and Chosen Elements](https://leetcode.com/problems/minimize-the-difference-between-target-and-chosen-elements/)

`m × n` 矩陣，每一列選一個數，總和和 `target` 的差最小是多少？同樣用可達集合，只是每一列是「從這一列選**一個**」：新的集合 = 所有 `reach << x` 的 OR。

```python
def minimize_the_difference(mat, target):
    reach = 1
    for row in mat:
        nxt = 0
        for x in set(row):
            nxt |= reach << x
        reach = nxt
    best = float('inf')
    s = 0
    while reach:
        if reach & 1:
            best = min(best, abs(s - target))
        reach >>= 1
        s += 1
    return best
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 內建計數、前導零、尾端零 | O(1) | O(1) |
| 子集合總和（總和 S、字組寬度 w） | O(n · S / w) | O(S / w) |

## 5. 常見錯誤

1. **`__builtin_popcount` 用在 `long long`**：只會算低 32 位，要用 `__builtin_popcountll`。
2. **`__builtin_clz(0)`**：未定義行為。
3. **bitset 大小不夠**：`reach << x` 超出的位會被捨棄，答案就錯了；大小要 ≥ 最大總和 + 1。
4. **Python 的 `bin(x)` 對負數**：會得到 `'-0b101'`，`count('1')` 數的是絕對值的 1。

## 練習

- [416](https://leetcode.com/problems/partition-equal-subset-sum/)、[1981](https://leetcode.com/problems/minimize-the-difference-between-target-and-chosen-elements/)（本篇例題）
- [762. Prime Number of Set Bits in Binary Representation](https://leetcode.com/problems/prime-number-of-set-bits-in-binary-representation/)：popcount 的直接應用
- [1356. Sort Integers by The Number of 1 Bits](https://leetcode.com/problems/sort-integers-by-the-number-of-1-bits/)：依 popcount 排序

下一篇：[09-4 典型位元技巧](/articles/09/04_bitwise_tricks)。
