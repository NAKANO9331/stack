---
title: 10-12. 數位動態規劃
order: 12
description: 逐位決定數字，以「是否貼齊上界」與「是否已開始」兩個旗標配合記憶化搜尋，計算範圍內符合條件的整數個數
tags:
  - 動態規劃
  - 數位 DP
  - 記憶化搜尋
date: '2026-12-06'
draft: false
---

# 數位動態規劃

題目問「`1` 到 `N` 之間，有幾個數滿足某個和**數字的每一位**有關的條件」，`N` 可能到 10⁹ 以上，不能逐一檢查。

**數位 DP** 將數字視為位數序列，**由最高位開始逐位決定**。每一步只需要保存前面各位的必要統計，即可計算其餘位數的填法數。

## 1. 狀態旗標

從高位往低位填，填到第 `i` 位時：

- **`tight`（是否還貼著上界）**：若前面各位皆與 `N` 相同，此位最多只能填到 `N` 的對應位；否則可填 0～9。
- **`started`（是否已經開始）**：前面是不是全部都是前導零？用來區分 `0012`（是 12）和真正的數字。題目和「數字裡有沒有 0」「位數」有關時才需要。

## 2. 通用模板

用記憶化搜尋：`count(i, state, tight, started)` = 從第 `i` 位填到最後，有幾種填法讓整個數滿足條件。`state` 是題目需要記的資訊。

```python
from functools import lru_cache


def count_up_to(n, step, accept, init):
    """數 1 … n 中有幾個數滿足條件。
    step(state, d) 回傳加入數字 d 之後的新狀態（回傳 None 代表不合法，直接剪掉）；
    accept(state) 判斷填完之後是否滿足條件；init 是一開始的狀態。"""
    digits = list(map(int, str(n)))

    @lru_cache(maxsize=None)
    def go(i, state, tight, started):
        if i == len(digits):
            return 1 if started and accept(state) else 0
        limit = digits[i] if tight else 9
        total = 0
        for d in range(limit + 1):
            if not started and d == 0:
                total += go(i + 1, state, tight and d == limit, False)   # 還是前導零
                continue
            new = step(state, d)
            if new is not None:
                total += go(i + 1, new, tight and d == limit, True)
        return total

    return go(0, init, True, False)
```

時間 = 位數 × 狀態數 × 10 × 2 × 2。每題只要設計 `state`、`step`、`accept`。

## 3. 例題

### 例題 1：[2376. Count Special Integers](https://leetcode.com/problems/count-special-integers/)

`1 … n` 中，**每一位數字都不相同**的數有幾個？狀態是「已經用過哪些數字」（10 個位元的 mask）。

```python
def count_special_numbers(n):
    def step(mask, d):
        if mask >> d & 1:
            return None                      # 這個數字用過了
        return mask | (1 << d)
    return count_up_to(n, step, lambda mask: True, 0)
```

### 例題 2：[233. Number of Digit One](https://leetcode.com/problems/number-of-digit-one/)

`0 … n` 中，數字 `1` 總共出現幾次？這題要的是**總次數**，不是「有幾個數」。直接寫專用的記憶化搜尋：回傳「後面所有填法中 1 的總數」，並把「前面已經出現的 1 的個數」當成狀態。

```python
def count_digit_one(n):
    digits = list(map(int, str(n)))

    @lru_cache(maxsize=None)
    def go(i, ones, tight):
        if i == len(digits):
            return ones
        limit = digits[i] if tight else 9
        return sum(go(i + 1, ones + (d == 1), tight and d == limit) for d in range(limit + 1))

    return go(0, 0, True)
```

（前導零不影響「1 的個數」，所以這題不需要 `started`。）

### 例題 3：[902. Numbers At Most N Given Digit Set](https://leetcode.com/problems/numbers-at-most-n-given-digit-set/)

只能用給定的數字（例如 `["1", "3", "5"]`）組成正整數，有幾個 `≤ n`？`step` 只允許集合裡的數字。

```python
def at_most_n_given_digit_set(digits, n):
    allowed = {int(d) for d in digits}
    return count_up_to(n, lambda s, d: s if d in allowed else None, lambda s: True, 0)
```

### 例題 4：[600. Non-negative Integers without Consecutive Ones](https://leetcode.com/problems/non-negative-integers-without-consecutive-ones/)

`0 … n` 中，**二進位**表示沒有連續兩個 1 的數有幾個？位數從十進位換成二進位，狀態是「上一位是不是 1」。

```python
def find_integers(n):
    bits = list(map(int, bin(n)[2:]))

    @lru_cache(maxsize=None)
    def go(i, prev_one, tight):
        if i == len(bits):
            return 1
        limit = bits[i] if tight else 1
        total = 0
        for b in range(limit + 1):
            if b == 1 and prev_one:
                continue
            total += go(i + 1, b == 1, tight and b == limit)
        return total

    return go(0, False, True)                # 包含 0
```

## 4. 區間 [L, R] 的答案

`count(L … R) = count(1 … R) − count(1 … L − 1)`。

```python
def count_special_in_range(low, high):
    return count_special_numbers(high) - (count_special_numbers(low - 1) if low > 1 else 0)
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 通用模板 | O(D × S × 10) | O(D × S) |

`D` 為位數，`S` 為附加狀態的數量。

## 6. 常見錯誤

1. **快取的鍵沒有包含 `tight`**：貼著上界和不貼著上界的答案不同。
2. **前導零被當成數字 0**：「每位都不同」時，`0012` 的兩個 0 不算重複；需要 `started`。
3. **把 0 算進「1 到 n」**：模板在 `started` 為假時不計數，0 不會被算到。
4. **同一個 `lru_cache` 在不同的 `n` 之間共用**：要在函式裡面定義，或呼叫前清空。
5. **狀態太大**：例如「數字總和」最多 9 × 位數，可以；「整個數字本身」就不行。

## 練習

- [2376](https://leetcode.com/problems/count-special-integers/)、[233](https://leetcode.com/problems/number-of-digit-one/)、[902](https://leetcode.com/problems/numbers-at-most-n-given-digit-set/)、[600](https://leetcode.com/problems/non-negative-integers-without-consecutive-ones/)（本篇例題）
- [357. Count Numbers with Unique Digits](https://leetcode.com/problems/count-numbers-with-unique-digits/)：2376 的簡化版
- [2719. Count of Integers](https://leetcode.com/problems/count-of-integers/)：狀態是數字總和，範圍用相減

回到[本章總覽](/articles/10/00_introduction)，用地圖複習十二種題型。
