---
title: 04-1. 二分搜尋的基本應用
order: 1
description: 以相同模板處理精確查找、插入位置、元素範圍、平方根、旋轉排序陣列、峰值與二維矩陣
tags:
  - 二分搜尋
  - 旋轉陣列
  - 峰值
date: '2026-12-06'
draft: false
---

# 二分搜尋的基本應用

本篇所有題目皆使用[上一篇](/articles/04/00_introduction)的模板，差異僅在於**判斷條件**：

```python
def first_true(lo, hi, cond):
    while lo < hi:
        mid = (lo + hi) // 2
        if cond(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

解題的第一步是定義條件：**目標為第一個滿足該條件的位置**，且條件必須具有「前段全假、後段全真」的單調性。

## 1. 排序陣列

### 例題 1：[704. Binary Search](https://leetcode.com/problems/binary-search/)

找 `target` 的索引，不存在回傳 `-1`。找第一個 `≥ target` 的位置，再檢查它是不是 `target`。

```python
def search(nums, target):
    i = first_true(0, len(nums), lambda i: nums[i] >= target)
    return i if i < len(nums) and nums[i] == target else -1
```

### 例題 2：[35. Search Insert Position](https://leetcode.com/problems/search-insert-position/)

如果存在就回傳位置，否則回傳它應該插入的位置。這正好就是 lower_bound。

```python
def search_insert(nums, target):
    return first_true(0, len(nums), lambda i: nums[i] >= target)
```

### 例題 3：[34. Find First and Last Position of Element in Sorted Array](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/)

找 `target` 的第一個和最後一個位置。第一個 = lower_bound；最後一個 = 第一個 `> target` 的位置減 1。

```python
def search_range(nums, target):
    first = first_true(0, len(nums), lambda i: nums[i] >= target)
    if first == len(nums) or nums[first] != target:
        return [-1, -1]
    last = first_true(0, len(nums), lambda i: nums[i] > target) - 1
    return [first, last]
```

### 例題 4：[69. Sqrt(x)](https://leetcode.com/problems/sqrtx/)

求 `⌊√x⌋`。在 `0 … x` 中找**第一個平方 `> x`** 的數，它減 1 就是答案。（不用浮點數，避免誤差。）

```python
def my_sqrt(x):
    return first_true(0, x + 1, lambda k: k * k > x) - 1
```

## 2. 部分有序但具單調性的陣列

### 例題 5：[153. Find Minimum in Rotated Sorted Array](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/)

排序陣列（沒有重複）被旋轉過，例如 `[4, 5, 6, 7, 0, 1, 2]`，找最小值。

和**最後一個元素**比較：最小值左邊的數（前半段）都 `> nums[-1]`，最小值和它右邊的數（後半段）都 `≤ nums[-1]`。所以「`nums[i] <= nums[-1]`」是單調的條件，第一個真的位置就是最小值。

```python
def find_min(nums):
    return nums[first_true(0, len(nums), lambda i: nums[i] <= nums[-1])]
```

### 例題 6：[33. Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/)

在旋轉過的排序陣列（沒有重複）中找 `target`。先用上題找出最小值的位置 `k`，陣列就分成兩段各自排序的 `[0, k)` 和 `[k, n)`。看 `target` 應該在哪一段，再在那一段裡做一般的二分。

```python
def search_rotated(nums, target):
    n = len(nums)
    k = first_true(0, n, lambda i: nums[i] <= nums[-1])       # 最小值的位置
    lo, hi = (k, n) if target <= nums[-1] else (0, k)         # 選定一段
    i = first_true(lo, hi, lambda i: nums[i] >= target)
    return i if i < hi and nums[i] == target else -1
```

把問題拆成兩次標準二分，比在一個迴圈裡判斷「mid 在哪一段、target 在哪一段」的寫法更不容易錯。

### 例題 7：[162. Find Peak Element](https://leetcode.com/problems/find-peak-element/)

找任一個**峰值**（比左右鄰居都大），可以假設 `nums[−1] = nums[n] = −∞`，相鄰元素不相等。

條件「`nums[i] > nums[i + 1]`」（往右是下坡）不一定在整個陣列單調，但有一個保證：**如果 `i` 是下坡，`i` 或它左邊必定有峰值；如果是上坡，右邊必定有峰值**（一路往上爬，最後必定會遇到下坡或碰到 −∞ 的邊界）。所以用同樣的二分，找到的「第一個下坡」位置必定是峰值。

```python
def find_peak_element(nums):
    n = len(nums)
    return first_true(0, n - 1, lambda i: nums[i] > nums[i + 1])
```

範圍是 `[0, n − 1)`：`i = n − 1` 時沒有 `nums[i + 1]`，如果前面都不是下坡，答案就是最後一個（它右邊是 −∞）。這題說明：**二分不一定需要整體單調，只需要「每一步都能確定答案在哪一半」**。

## 3. 二維矩陣

### 例題 8：[74. Search a 2D Matrix](https://leetcode.com/problems/search-a-2d-matrix/)

`m × n` 矩陣，每列遞增，而且每列第一個數大於上一列最後一個數。整個矩陣攤平之後就是一個排序陣列：索引 `i` 對應 `matrix[i // n][i % n]`。

```python
def search_matrix(matrix, target):
    m, n = len(matrix), len(matrix[0])
    i = first_true(0, m * n, lambda i: matrix[i // n][i % n] >= target)
    return i < m * n and matrix[i // n][i % n] == target
```

（如果矩陣只是「每列遞增、每行遞增」，例如 [240](https://leetcode.com/problems/search-a-2d-matrix-ii/)，就不能攤平，要從右上角開始走：比 target 大就往左，小就往下。）

## 4. C++ 寫法

C++ 的 `lower_bound`／`upper_bound` 直接對排序容器使用：

```cpp
vector<int> searchRange(const vector<int>& nums, int target) {
    auto first = lower_bound(nums.begin(), nums.end(), target);
    if (first == nums.end() || *first != target) return {-1, -1};
    auto last = upper_bound(nums.begin(), nums.end(), target);
    return {int(first - nums.begin()), int(last - nums.begin()) - 1};
}
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 一維查找、旋轉陣列、峰值 | O(log n) | O(1) |
| 平方根 | O(log x) | O(1) |
| m × n 排序矩陣 | O(log(mn)) | O(1) |

## 6. 常見錯誤

1. **旋轉陣列和 `nums[0]` 比較**：沒有旋轉時（整個遞增），和 `nums[0]` 比的條件會全假，要特別處理；和 `nums[-1]` 比則不用。
2. **峰值題的範圍寫成 `[0, n)`**：`mid = n − 1` 時存取 `nums[n]` 越界。
3. **平方根用浮點數**：`int(x ** 0.5)` 在大數時可能差 1。
4. **找最後一個位置時忘了先確認存在**。
5. **二維攤平時列、行顛倒**：索引 `i` 是 `(i // 欄數, i % 欄數)`。

## 練習

- [704](https://leetcode.com/problems/binary-search/)、[35](https://leetcode.com/problems/search-insert-position/)、[34](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/)、[69](https://leetcode.com/problems/sqrtx/)、[153](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/)、[33](https://leetcode.com/problems/search-in-rotated-sorted-array/)、[162](https://leetcode.com/problems/find-peak-element/)、[74](https://leetcode.com/problems/search-a-2d-matrix/)（本篇例題）
- [81. Search in Rotated Sorted Array II](https://leetcode.com/problems/search-in-rotated-sorted-array-ii/)：有重複時單調性會被破壞，最壞變成 O(n)
- [852. Peak Index in a Mountain Array](https://leetcode.com/problems/peak-index-in-a-mountain-array/)：162 的簡化版
- 技巧課程：[lower_bound](/patterns/lower-bound)、[單調判斷](/patterns/monotone-judgment)

下一篇：[04-2 對答案二分搜尋](/articles/04/02_binary_search_on_answer)。
