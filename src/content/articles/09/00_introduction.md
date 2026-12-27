---
title: 09-0. 位元運算總覽
order: 0
description: 整數的二進位與二補數表示、Python 與 C++ 整數型別的差異，以及以遮罩表示集合
tags:
  - 位元運算
  - 二進位
  - 補數
  - 基礎概念
date: '2026-12-06'
draft: false
---

# 位元運算總覽

整數在電腦中以二進位表示。**位元運算**直接操作這些位元，通常只需要一個 CPU 指令，並可用單一整數**同時表示多個布林值**。

## 1. 二進位

十進位的 `13` = 8 + 4 + 1 = `1101₂`：從右邊數第 `i` 位（從 0 開始）代表 `2^i`。

```python
def to_binary(x, width=8):
    """非負整數 → 固定寬度的二進位字串。"""
    return format(x, f'0{width}b')


def from_binary(s):
    return int(s, 2)


def bit_at(x, i):
    """x 的第 i 位（從右邊、從 0 數）。"""
    return x >> i & 1
```

`bin(13)` 回傳 `'0b1101'`；`int('1101', 2)` 回傳 13。

## 2. 負數：二補數

有號整數用**二補數**（two's complement）表示：`−x` 等於「`x` 的每一位反轉，再加 1」。以 8 位元為例：

```
 5  = 0000 0101
~5  = 1111 1010
−5  = 1111 1011    （~5 + 1）
```

優點是加減法不用區分正負：`5 + (−5)` = `0000 0101 + 1111 1011` = `1 0000 0000`，超出 8 位的進位被捨棄，恰好是 0。

在二補數下，**最高位是 1 代表負數**；8 位元的範圍是 `−128 … 127`，32 位元是 `−2³¹ … 2³¹ − 1`。

**兩個實用的恆等式**：

- `~x == −x − 1`
- `−x == ~x + 1`，所以 `x & −x` 只留下 `x` **最低位的 1**（lowbit）。

## 3. Python 和 C++ 的差異

| | Python | C++ |
|---|---|---|
| 整數寬度 | **無限**（自動變大） | 固定：`int` 通常 32 位，`long long` 64 位 |
| 溢位 | 不會發生 | 有號整數溢位是未定義行為 |
| 負數右移 | 算術右移（補 1） | 實作定義（通常也是算術右移） |
| 負數的二進位 | 概念上左邊有**無限多個 1** | 固定位數 |

所以 Python 處理「32 位元」的題目時，要自己用遮罩截斷：

```python
MASK32 = 0xFFFFFFFF


def to_int32(x):
    """把任意 Python 整數截成 32 位元有號整數。"""
    x &= MASK32
    return x - (1 << 32) if x >> 31 else x


def to_uint32(x):
    return x & MASK32
```

## 4. 遮罩：以整數表示集合

`n` 個元素是否存在，可以用一個 `n` 位元的整數 `mask` 表示：第 `i` 位是 1 代表第 `i` 個有。

| 操作 | 寫法 |
|---|---|
| 第 `i` 個在不在 | `mask >> i & 1` |
| 加入第 `i` 個 | `mask \| (1 << i)` |
| 移除第 `i` 個 | `mask & ~(1 << i)` |
| 切換第 `i` 個 | `mask ^ (1 << i)` |
| 全部 `n` 個 | `(1 << n) − 1` |
| 個數 | `bin(mask).count('1')` |
| 聯集、交集、差集 | `a \| b`、`a & b`、`a & ~b` |

例如 26 個小寫字母「出現過哪些」，用一個整數就能表示，比較兩個字串有沒有共同字母只要 `a & b != 0`。

```python
def letter_mask(word):
    m = 0
    for ch in word:
        m |= 1 << (ord(ch) - ord('a'))
    return m
```

### 例題：[318. Maximum Product of Word Lengths](https://leetcode.com/problems/maximum-product-of-word-lengths/)

找兩個**沒有共同字母**的單字，長度乘積最大。先把每個單字變成字母遮罩，兩兩比較時 `&` 一下就知道有沒有共同字母。

```python
def max_product(words):
    masks = [letter_mask(w) for w in words]
    best = 0
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            if masks[i] & masks[j] == 0:
                best = max(best, len(words[i]) * len(words[j]))
    return best
```

## 5. 位元運算的用途

1. **快**：單一指令。
2. **省空間**：64 個布林值放進一個整數。
3. **集合運算一次完成**：聯集、交集是一個 `|`、`&`。
4. **狀態壓縮**：讓「集合」可以當成陣列索引，例如 [狀態壓縮 DP](/articles/10/07_bitmask_dp)。

## 6. 本章的地圖

| 文章 | 內容 |
|---|---|
| [09-1](/articles/09/01_bitwise_operations) | 六個運算子、優先順序、常用操作、XOR 的性質 |
| [09-2](/articles/09/02_advanced_bitwise) | 列舉子集合與子遮罩、逐位統計、區間的 AND |
| [09-3](/articles/09/03_bit_library) | 內建函式：popcount、bit_length、bitset |
| [09-4](/articles/09/04_bitwise_tricks) | 經典技巧：反轉位元、最高位、不用加號的加法 |
| [09-5](/articles/09/05_bit_dp) | 位元與 DP：子集合和（SOS）、指派、格雷碼 |

技巧課程：[位元基礎](/patterns/bit-basic)、[XOR 技巧](/patterns/bit-xor)。

## 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 單次位元運算（固定寬度整數） | O(1) | O(1) |

下一篇：[09-1 位元運算子與 XOR 的性質](/articles/09/01_bitwise_operations)。
