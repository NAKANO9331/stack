---
title: 02-3. 分治法：拆開、解決、合併
order: 3
description: 把問題拆成互不重疊的子問題分別解決再合併；用主定理估算複雜度，並以快速冪、多數元素、最大子陣列、為運算式加括號為例
tags:
  - 分治法
  - 遞迴
  - 快速冪
date: '2026-12-06'
draft: false
---

# 分治法：拆開、解決、合併

**分治法**（divide and conquer）三步驟：

1. **拆開**：把問題拆成幾個**互不重疊**、規模較小的同類問題。
2. **解決**：遞迴解決每個子問題（夠小就直接解）。
3. **合併**：把子問題的答案組合成原問題的答案。

[合併排序](/articles/02/01_sorting)是標準例子：拆成左右兩半、各自排序、合併。

和[動態規劃](/articles/02/04_dynamic_programming)的差別：分治的子問題**不重疊**，所以不需要存答案；DP 的子問題會重疊，所以要存。

## 1. 複雜度：主定理

如果一個規模 `n` 的問題拆成 `a` 個規模 `n / b` 的子問題，合併花 `O(n^d)`：

```
T(n) = a · T(n / b) + O(n^d)
```

| 情況 | 結果 | 例子 |
|---|---|---|
| `d > log_b a` | O(n^d) | 合併成本主導 |
| `d = log_b a` | O(n^d log n) | 合併排序：a = 2, b = 2, d = 1 → O(n log n) |
| `d < log_b a` | O(n^(log_b a)) | 子問題數量主導 |

二分搜尋：`a = 1, b = 2, d = 0` → `O(log n)`。快速冪：同樣是 `O(log n)`。

## 2. 例題

### 例題 1：[50. Pow(x, n)](https://leetcode.com/problems/powx-n/)

計算 `xⁿ`（`n` 可以是負數）。`xⁿ = (x^(n/2))²`，`n` 是奇數時再乘一個 `x`。每次規模減半，`O(log n)`。

```python
def my_pow(x, n):
    if n < 0:
        return 1 / my_pow(x, -n)
    if n == 0:
        return 1.0
    half = my_pow(x, n // 2)                 # 子問題只算一次，不要寫成 my_pow(...) * my_pow(...)
    return half * half * (x if n % 2 else 1)
```

如果寫成 `my_pow(x, n // 2) * my_pow(x, n // 2)`，兩個子問題其實一樣，卻各算一次，就變回 `O(n)`。整數版的快速冪（取餘數）在[數論章](/articles/12/04_fast_power)。

C++ 版本（迭代）：

```cpp
double myPow(double x, long long n) {
    if (n < 0) { x = 1 / x; n = -n; }
    double result = 1;
    while (n) {
        if (n & 1) result *= x;              // 這一位是 1，乘上目前的 x^(2^k)
        x *= x;
        n >>= 1;
    }
    return result;
}
```

### 例題 2：[169. Majority Element](https://leetcode.com/problems/majority-element/)

找出現次數超過 `n / 2` 的元素（保證存在）。分治：左右兩半各自的多數元素，其中之一一定是整體的多數元素（如果整體的多數元素在兩半都不是多數，它在兩半各自都 ≤ 一半，加起來也 ≤ 一半，矛盾）。合併時數一下兩個候選誰比較多。

```python
def majority_element(nums):
    def solve(lo, hi):                       # [lo, hi)
        if hi - lo == 1:
            return nums[lo]
        mid = (lo + hi) // 2
        a, b = solve(lo, mid), solve(mid, hi)
        if a == b:
            return a
        ca = sum(1 for i in range(lo, hi) if nums[i] == a)
        cb = sum(1 for i in range(lo, hi) if nums[i] == b)
        return a if ca > cb else b
    return solve(0, len(nums))
```

`O(n log n)`。這題還有 `O(n)`、`O(1)` 空間的 Boyer-Moore 投票法：相同的加票、不同的互相抵銷，最後剩下的就是多數元素。

```python
def majority_vote(nums):
    candidate, count = None, 0
    for x in nums:
        if count == 0:
            candidate = x
        count += 1 if x == candidate else -1
    return candidate
```

### 例題 3：[53. Maximum Subarray](https://leetcode.com/problems/maximum-subarray/) 的分治解

最大子陣列要嘛完全在左半、要嘛完全在右半、要嘛**跨過中間**。跨過中間的，等於「從中間往左延伸的最大和」+「從中間往右延伸的最大和」，可以 `O(n)` 算出。總共 `O(n log n)`。

```python
def max_subarray_dc(nums):
    def solve(lo, hi):                       # [lo, hi]
        if lo == hi:
            return nums[lo]
        mid = (lo + hi) // 2
        best_left, s = float('-inf'), 0
        for i in range(mid, lo - 1, -1):
            s += nums[i]
            best_left = max(best_left, s)
        best_right, s = float('-inf'), 0
        for i in range(mid + 1, hi + 1):
            s += nums[i]
            best_right = max(best_right, s)
        return max(solve(lo, mid), solve(mid + 1, hi), best_left + best_right)
    return solve(0, len(nums) - 1)
```

（Kadane 的 `O(n)` 更快，但這個「跨中間」的想法在其他題目很有用。）

### 例題 4：[241. Different Ways to Add Parentheses](https://leetcode.com/problems/different-ways-to-add-parentheses/)

運算式（數字和 `+ - *`）加上括號的所有方式，各自的結果（可重複）。以**每個運算子**作為「最後算的那一個」拆成左右兩邊，左右各自的所有結果兩兩組合。

```python
def diff_ways_to_compute(expression):
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def solve(expr):
        if expr.isdigit():
            return [int(expr)]
        out = []
        for i, ch in enumerate(expr):
            if ch in '+-*':
                for a in solve(expr[:i]):
                    for b in solve(expr[i + 1:]):
                        out.append(a + b if ch == '+' else a - b if ch == '-' else a * b)
        return out
    return solve(expression)
```

（同樣的子運算式會出現很多次，加上快取就變成了 DP——分治和 DP 的界線就在「子問題是否重疊」。）

## 3. 常見錯誤

1. **子問題算兩次**：快速冪要先存 `half`。
2. **遞迴沒有正確的終止條件**：規模 0 或 1 時要直接回傳。
3. **合併時漏掉「跨越」的情況**：最大子陣列、逆序對都要處理跨過中間的部分。
4. **切割不平均**：每次只切掉一個元素，深度變成 O(n)（快速排序的最壞情況）。

## 練習

- [50](https://leetcode.com/problems/powx-n/)、[169](https://leetcode.com/problems/majority-element/)、[53](https://leetcode.com/problems/maximum-subarray/)、[241](https://leetcode.com/problems/different-ways-to-add-parentheses/)（本篇例題）
- [240. Search a 2D Matrix II](https://leetcode.com/problems/search-a-2d-matrix-ii/)：也有分治解
- [23. Merge k Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/)：兩兩合併的分治版

下一篇：[02-4 動態規劃入門](/articles/02/04_dynamic_programming)。
