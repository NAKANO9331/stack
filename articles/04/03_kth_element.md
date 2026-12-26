---
title: 04-3. 第 k 個元素：排序、堆、快速選擇與值域二分
order: 3
description: 求第 k 小／前 k 大／中位數的四種方法各自的時間與適用情況；附快速選擇、在排序矩陣上做值域二分、兩個排序陣列的中位數
tags:
  - 二分搜尋
  - 快速選擇
  - 堆
  - Top K
date: '2026-12-06'
draft: false
---

# 第 k 個元素：排序、堆、快速選擇與值域二分

「第 k 小」「前 k 大」「中位數」是同一類問題。四種主要方法：

| 方法 | 時間 | 額外空間 | 什麼時候用 |
|---|---|---|---|
| 排序 | O(n log n) | 看排序 | 最簡單；n 不大或本來就要排序 |
| 大小為 k 的堆 | O(n log k) | O(k) | k 遠小於 n；資料是**串流**（一個一個進來） |
| 快速選擇 | 平均 O(n) | O(1) | 只要第 k 個、可以改動陣列 |
| 值域二分 | O(n log(值域)) | O(1) | 資料有結構（排序矩陣、排序陣列對），能快速數「≤ x 的有幾個」 |

## 1. 堆：維持「目前最大的 k 個」

### 例題 1：[215. Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/)

求陣列中第 `k` 大的元素。

用一個大小為 `k` 的**最小堆**存「目前看到的最大 `k` 個數」。堆頂是這 `k` 個裡最小的，也就是第 `k` 大。新數比堆頂大，就替換堆頂。

```python
import heapq


def find_kth_largest_heap(nums, k):
    heap = nums[:k]
    heapq.heapify(heap)
    for x in nums[k:]:
        if x > heap[0]:
            heapq.heapreplace(heap, x)       # 彈出最小、放入 x
    return heap[0]
```

## 2. 快速選擇：分割之後只往一邊走

快速排序的分割（partition）會把 pivot 放到它**排序後的最終位置**，左邊都比它小、右邊都不比它小。如果那個位置剛好是我們要的索引，就找到了；否則**只需要遞迴到一邊**。平均每次範圍減半，總共 `n + n/2 + n/4 + … = O(n)`。

<array-viz data-id="quickselect"></array-viz>

最壞情況（每次 pivot 都選到最大或最小）是 `O(n²)`，所以實作時**隨機選 pivot**。

```python
import random


def quickselect(nums, k):
    """回傳第 k 小（k 從 1 開始）。會改動 nums 的順序。"""
    target = k - 1
    lo, hi = 0, len(nums) - 1
    while True:
        p = random.randint(lo, hi)
        nums[p], nums[hi] = nums[hi], nums[p]      # 隨機 pivot 換到最後
        pivot = nums[hi]
        i = lo
        for j in range(lo, hi):                    # Lomuto 分割
            if nums[j] < pivot:
                nums[i], nums[j] = nums[j], nums[i]
                i += 1
        nums[i], nums[hi] = nums[hi], nums[i]      # pivot 放到最終位置 i
        if i == target:
            return nums[i]
        if i < target:
            lo = i + 1
        else:
            hi = i - 1


def find_kth_largest(nums, k):
    return quickselect(list(nums), len(nums) - k + 1)   # 第 k 大 = 第 n − k + 1 小
```

注意：陣列有**大量重複值**時，Lomuto 分割會退化（相同的數全部跑到一邊）。實務上可以改用三向分割（小於、等於、大於），或直接用 `heapq.nlargest`／`sorted`。C++ 有現成的 `std::nth_element`。

```cpp
int findKthLargest(vector<int> nums, int k) {
    // nth_element 讓第 (n − k) 個位置放上排序後該在那裡的數，平均 O(n)
    nth_element(nums.begin(), nums.begin() + (nums.size() - k), nums.end());
    return nums[nums.size() - k];
}
```

### 例題 2：[347. Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/)

回傳出現次數最多的 `k` 個數。次數最多是 `n`，可以用**桶子**：`buckets[c]` 放出現 `c` 次的數，從大到小收集，`O(n)`。

```python
from collections import Counter


def top_k_frequent(nums, k):
    count = Counter(nums)
    buckets = [[] for _ in range(len(nums) + 1)]
    for x, c in count.items():
        buckets[c].append(x)
    out = []
    for c in range(len(nums), 0, -1):
        for x in buckets[c]:
            out.append(x)
            if len(out) == k:
                return out
    return out
```

## 3. 值域二分：數「≤ x 的有幾個」

如果能快速算出 `count(x) =`「`≤ x` 的元素有幾個」，那**第 k 小就是第一個讓 `count(x) ≥ k` 的 `x`**——這是一個單調的條件，可以在值的範圍上二分。

### 例題 3：[378. Kth Smallest Element in a Sorted Matrix](https://leetcode.com/problems/kth-smallest-element-in-a-sorted-matrix/)

`n × n` 矩陣，每列、每行都遞增，求第 `k` 小。

`count(x)`：從左下角出發，數字 `≤ x` 就把這一欄上面全部算進去、往右走；否則往上走。`O(n)`。

```python
def kth_smallest_matrix(matrix, k):
    n = len(matrix)

    def count_le(x):
        r, c, total = n - 1, 0, 0
        while r >= 0 and c < n:
            if matrix[r][c] <= x:
                total += r + 1                # 這一欄的第 0..r 列都 ≤ x
                c += 1
            else:
                r -= 1
        return total

    lo, hi = matrix[0][0], matrix[-1][-1]
    while lo < hi:
        mid = (lo + hi) // 2
        if count_le(mid) >= k:
            hi = mid
        else:
            lo = mid + 1
    return lo
```

為什麼回傳的 `lo` 一定是矩陣裡的數？因為「`count(x) ≥ k` 的第一個 `x`」一定是某個元素的值：比它小 1 的值 `count` 還不到 `k`，所以從 `x − 1` 到 `x` 一定多了矩陣裡等於 `x` 的元素。

## 4. 中位數

### 例題 4：[295. Find Median from Data Stream](https://leetcode.com/problems/find-median-from-data-stream/)

數字一個一個加入，隨時要回答目前的中位數。

用兩個堆：`low` 是**最大堆**，存較小的一半；`high` 是**最小堆**，存較大的一半。保持 `len(low) == len(high)` 或多 1。中位數就在兩個堆頂。

```python
class MedianFinder:
    def __init__(self):
        self.low = []                        # 最大堆（存負數）
        self.high = []                       # 最小堆

    def add_num(self, num):
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))   # low 的最大值移到 high
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def find_median(self):
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
```

每次加入先放進 `low`、再把 `low` 的最大值移給 `high`，保證 `low` 的所有數 ≤ `high` 的所有數；再視情況搬回來平衡大小。

### 例題 5：[4. Median of Two Sorted Arrays](https://leetcode.com/problems/median-of-two-sorted-arrays/)

兩個排序陣列 `a`（長 `m`）、`b`（長 `n`），求合併後的中位數，要求 `O(log(min(m, n)))`。

想法：在 `a` 切一刀取前 `i` 個、在 `b` 取前 `j = half − i` 個（`half = (m + n + 1) // 2`），這 `half` 個數要剛好是合併後最小的 `half` 個。條件是 `a[i − 1] ≤ b[j]` 而且 `b[j − 1] ≤ a[i]`。

`i` 越大，`a[i − 1]` 越大、`b[j]` 越小……「`a[i] ≥ b[j − 1]`」對 `i` 是單調的（假…假真…真），所以可以找**第一個讓 `a[i] ≥ b[j − 1]` 成立的 `i`**，它就是正確的切法。

```python
def find_median_sorted_arrays(a, b):
    if len(a) > len(b):
        a, b = b, a                          # 在短的那個上二分
    m, n = len(a), len(b)
    half = (m + n + 1) // 2
    NEG, POS = float('-inf'), float('inf')

    def get(arr, i):
        return NEG if i < 0 else POS if i >= len(arr) else arr[i]

    lo, hi = 0, m
    while lo < hi:
        i = (lo + hi) // 2
        j = half - i
        if get(a, i) >= get(b, j - 1):
            hi = i
        else:
            lo = i + 1
    i, j = lo, half - lo
    left_max = max(get(a, i - 1), get(b, j - 1))
    if (m + n) % 2:
        return float(left_max)
    right_min = min(get(a, i), get(b, j))
    return (left_max + right_min) / 2
```

## 5. 常見錯誤

1. **第 k 大和第 k 小搞混**：第 k 大 = 第 `n − k + 1` 小。
2. **求第 k 大卻用最大堆存全部**：`O(n log n)`，失去用堆的意義。要用大小 `k` 的**最小**堆。
3. **快速選擇用固定 pivot**：排好序的輸入會退化成 `O(n²)`。
4. **值域二分回傳不在陣列裡的值**：條件必須是「`count(x) ≥ k` 的第一個 `x`」，而不是「`count(x) == k`」。
5. **兩個堆求中位數沒有維持「low 全部 ≤ high」**：只平衡大小是不夠的。

## 練習

- [215](https://leetcode.com/problems/kth-largest-element-in-an-array/)、[347](https://leetcode.com/problems/top-k-frequent-elements/)、[378](https://leetcode.com/problems/kth-smallest-element-in-a-sorted-matrix/)、[295](https://leetcode.com/problems/find-median-from-data-stream/)、[4](https://leetcode.com/problems/median-of-two-sorted-arrays/)（本篇例題）
- [703. Kth Largest Element in a Stream](https://leetcode.com/problems/kth-largest-element-in-a-stream/)：215 的串流版
- [973. K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/)：大小 k 的最大堆
- [658. Find K Closest Elements](https://leetcode.com/problems/find-k-closest-elements/)：二分找視窗起點
- [373. Find K Pairs with Smallest Sums](https://leetcode.com/problems/find-k-pairs-with-smallest-sums/)：多路合併的堆
- 技巧課程：[Top K](/patterns/top-k)

回到[本章總覽](/articles/04/00_introduction)複習模板。
