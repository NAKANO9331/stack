---
title: 02-1. 排序演算法
order: 1
description: 插入排序、合併排序、快速排序、堆排序與計數排序的原理、複雜度與穩定性；用合併排序順便數逆序對，並學會在 Python 和 C++ 用自訂規則排序
tags:
  - 排序
  - 合併排序
  - 快速排序
  - 計數排序
date: '2026-12-06'
draft: false
---

# 排序演算法

實務上幾乎都用語言內建的排序（Python 的 `sorted` 是 Timsort，C++ 的 `std::sort` 是 introsort），但了解排序演算法的原理很重要：**合併排序**的「分治＋合併」、**快速排序**的「分割」，在很多題目裡會單獨出現。

| 演算法 | 平均 | 最壞 | 額外空間 | 穩定 |
|---|---|---|---|---|
| 插入排序 | O(n²) | O(n²) | O(1) | 是 |
| 合併排序 | O(n log n) | O(n log n) | O(n) | 是 |
| 快速排序 | O(n log n) | O(n²) | O(log n) | 否 |
| 堆排序 | O(n log n) | O(n log n) | O(1) | 否 |
| 計數排序 | O(n + k) | O(n + k) | O(k) | 是 |

**穩定**：相等的元素排序後保持原本的先後順序。依多個欄位排序時很重要（例如先依分數、分數相同再依原本的報名順序）。

## 1. 插入排序：小資料的好選擇

像整理手上的撲克牌：拿起下一張，往左找到它的位置插進去。

<array-viz data-id="insertion-sort"></array-viz>

```python
def insertion_sort(a):
    a = list(a)
    for i in range(1, len(a)):
        x = a[i]
        j = i - 1
        while j >= 0 and a[j] > x:          # 比 x 大的往右移
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = x
    return a
```

資料**幾乎已經排好**時接近 O(n)，所以內建排序在小區段會切換成插入排序。

## 2. 合併排序：分治的典範

1. 把陣列分成左右兩半，各自排序（遞迴）。
2. **合併**兩個排好的半段：比較兩邊最前面的數，小的先放。

<array-viz data-id="merge-sort"></array-viz>

```python
def merge_sort(a):
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:              # <= 讓相等時左邊先放，保持穩定
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    return out + left[i:] + right[j:]
```

共有 `log n` 層，每層合併的總工作量是 `O(n)`，所以永遠是 `O(n log n)`。

### 例題 1：數逆序對（[LCR 170 / 劍指 Offer 51](https://leetcode.cn/problems/shu-zu-zhong-de-ni-xu-dui-lcof/)）

逆序對是 `i < j` 且 `a[i] > a[j]` 的數對。合併時，每當右半的 `right[j]` 先被放出去，左半**剩下的** `len(left) − i` 個數都比它大，而且都在它左邊——一次就數到這麼多個逆序對。

```python
def count_inversions(a):
    def sort(arr):
        if len(arr) <= 1:
            return list(arr), 0
        mid = len(arr) // 2
        left, cl = sort(arr[:mid])
        right, cr = sort(arr[mid:])
        out, i, j, cnt = [], 0, 0, cl + cr
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                out.append(left[i])
                i += 1
            else:
                out.append(right[j])
                cnt += len(left) - i         # 左邊剩下的都比 right[j] 大
                j += 1
        return out + left[i:] + right[j:], cnt
    return sort(a)[1]
```

## 3. 快速排序：分割

1. 選一個 **pivot**。
2. **分割**：比 pivot 小的放左邊，其餘放右邊，pivot 放在中間（它的最終位置）。
3. 對左右兩邊遞迴。

```python
import random


def quick_sort(a):
    a = list(a)

    def sort(lo, hi):
        if lo >= hi:
            return
        p = random.randint(lo, hi)              # 隨機 pivot，避免最壞情況
        a[p], a[hi] = a[hi], a[p]
        pivot, i = a[hi], lo
        for j in range(lo, hi):
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        sort(lo, i - 1)
        sort(i + 1, hi)

    sort(0, len(a) - 1)
    return a
```

pivot 剛好選到最大或最小時，每次只排除一個元素，退化成 `O(n²)`——所以要**隨機**選 pivot。只要第 k 個元素時，只遞迴一邊就是[快速選擇](/articles/04/03_kth_element)。

C++ 版本（合併排序）：

```cpp
void mergeSort(vector<int>& a, int lo, int hi, vector<int>& buf) {   // 排序 [lo, hi)
    if (hi - lo <= 1) return;
    int mid = (lo + hi) / 2;
    mergeSort(a, lo, mid, buf);
    mergeSort(a, mid, hi, buf);
    int i = lo, j = mid, k = lo;
    while (i < mid && j < hi) buf[k++] = a[i] <= a[j] ? a[i++] : a[j++];
    while (i < mid) buf[k++] = a[i++];
    while (j < hi) buf[k++] = a[j++];
    copy(buf.begin() + lo, buf.begin() + hi, a.begin() + lo);
}
```

## 4. 堆排序與計數排序

**堆排序**：把陣列建成[堆](/articles/11/03_heap_intro)，反覆取出最小值。`O(n log n)`、原地，但不穩定。

```python
import heapq


def heap_sort(a):
    h = list(a)
    heapq.heapify(h)                         # O(n)
    return [heapq.heappop(h) for _ in range(len(h))]
```

**計數排序**：值的範圍 `k` 不大時（例如成績 0～100），數每個值出現幾次，再依序輸出。`O(n + k)`，比任何比較排序的下限 `O(n log n)` 還快。

```python
def counting_sort(a, max_value):
    count = [0] * (max_value + 1)
    for x in a:
        count[x] += 1
    return [v for v in range(max_value + 1) for _ in range(count[v])]
```

## 5. 自訂排序規則

### 例題 2：[179. Largest Number](https://leetcode.com/problems/largest-number/)

把一組非負整數排成一列，組成最大的數（回傳字串）。規則：`a` 應該在 `b` 前面，當且僅當 `a + b > b + a`（字串串接）。這不是一般的大小比較，要自訂比較函式。

```python
from functools import cmp_to_key


def largest_number(nums):
    strs = [str(x) for x in nums]
    strs.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else (1 if a + b < b + a else 0)))
    result = ''.join(strs)
    return '0' if result[0] == '0' else result     # 全部是 0 時回傳 "0"
```

多數情況用 `key` 就夠了，例如「依長度、長度相同依字典序」：`sorted(words, key=lambda w: (len(w), w))`；要遞減就把數字取負號。

C++ 的寫法：`sort(v.begin(), v.end(), [](const auto& a, const auto& b) { return a.size() < b.size(); });`，比較函式必須是「嚴格小於」（相等時回傳 false），否則行為未定義。

## 6. 常見錯誤

1. **快速排序固定選第一個或最後一個當 pivot**：排好序的輸入會退化成 O(n²)。
2. **合併時用 `<` 而不是 `<=`**：失去穩定性。
3. **C++ 比較函式在相等時回傳 true**：違反嚴格弱序，可能當機。
4. **179 題沒處理全為 0**：會回傳 `"000"`。
5. **計數排序用在值域很大的資料**：記憶體爆掉。

## 練習

- [912. Sort an Array](https://leetcode.com/problems/sort-an-array/)：自己實作合併排序或快速排序
- [179. Largest Number](https://leetcode.com/problems/largest-number/)（本篇例題）
- [75. Sort Colors](https://leetcode.com/problems/sort-colors/)：三向分割
- [56. Merge Intervals](https://leetcode.com/problems/merge-intervals/)：排序後一次掃描
- 技巧課程：[排序後配對](/patterns/sort-match)

下一篇：[02-2 暴力法](/articles/02/02_brute_force)。
