---
title: 11-1. 前綴和與差分陣列
order: 1
description: 前綴和將區間和轉換為兩數相減，差分陣列將區間加值轉換為兩次單點修改；搭配雜湊表計算和為 k 的子陣列數
tags:
  - 前綴和
  - 差分陣列
  - 雜湊表
date: '2026-12-06'
draft: false
---

# 前綴和與差分陣列

## 1. 前綴和

定義 `prefix[i]` = `nums` **前 `i` 個**數的和（`prefix[0] = 0`）。那麼：

```
nums[l] + … + nums[r] = prefix[r + 1] − prefix[l]
```

建表 `O(n)`，之後每次區間和 `O(1)`。

<array-viz data-id="prefix-sum"></array-viz>

```python
from itertools import accumulate


def build_prefix(nums):
    return [0] + list(accumulate(nums))      # prefix[i] = sum(nums[:i])


def range_sum(prefix, l, r):
    return prefix[r + 1] - prefix[l]
```

多開一格（`prefix[0] = 0`）的優點：`l = 0` 時不用特別處理。

### 例題 1：[303. Range Sum Query - Immutable](https://leetcode.com/problems/range-sum-query-immutable/)

```python
class NumArray:
    def __init__(self, nums):
        self.prefix = build_prefix(nums)

    def sum_range(self, left, right):
        return range_sum(self.prefix, left, right)
```

C++ 版本：

```cpp
class NumArray {
    vector<long long> prefix;
public:
    NumArray(const vector<int>& nums) : prefix(nums.size() + 1, 0) {
        for (size_t i = 0; i < nums.size(); i++) prefix[i + 1] = prefix[i] + nums[i];
    }
    long long sumRange(int left, int right) { return prefix[right + 1] - prefix[left]; }
};
```

## 2. 前綴和與雜湊表：子陣列計數

「和為 `k` 的子陣列」等於「找兩個前綴和，差是 `k`」：`prefix[j] − prefix[i] = k`，也就是 `prefix[i] = prefix[j] − k`。從左到右掃，用雜湊表記住**每個前綴和出現了幾次**，每到一個 `j`，查 `prefix[j] − k` 之前出現過幾次。

這個方法**允許負數**，是[滑動視窗](/articles/03/02_variable_length_window)做不到的。

### 例題 2：[560. Subarray Sum Equals K](https://leetcode.com/problems/subarray-sum-equals-k/)

```python
from collections import defaultdict


def subarray_sum(nums, k):
    count = defaultdict(int)
    count[0] = 1                             # 空前綴：讓「從頭開始」的子陣列也能被數到
    s = total = 0
    for x in nums:
        s += x
        total += count[s - k]
        count[s] += 1
    return total
```

### 例題 3：[974. Subarray Sums Divisible by K](https://leetcode.com/problems/subarray-sums-divisible-by-k/)

和能被 `k` 整除 ⇔ 兩個前綴和**除以 `k` 的餘數相同**。所以改數「餘數」出現的次數。（Python 的 `%` 對負數也回傳非負的餘數；C++ 要寫 `((s % k) + k) % k`。）

```python
def subarrays_div_by_k(nums, k):
    count = defaultdict(int)
    count[0] = 1
    s = total = 0
    for x in nums:
        s = (s + x) % k
        total += count[s]
        count[s] += 1
    return total
```

### 例題 4：[523. Continuous Subarray Sum](https://leetcode.com/problems/continuous-subarray-sum/)

有沒有**長度至少 2**、和是 `k` 的倍數的子陣列？記錄每個餘數**最早**出現的位置，再出現時檢查距離是否 ≥ 2。

```python
def check_subarray_sum(nums, k):
    first = {0: -1}                          # 餘數 → 最早的前綴結束位置
    s = 0
    for i, x in enumerate(nums):
        s = (s + x) % k
        if s in first:
            if i - first[s] >= 2:
                return True
        else:
            first[s] = i
    return False
```

### 例題 5：[525. Contiguous Array](https://leetcode.com/problems/contiguous-array/)

二進位陣列中，`0` 和 `1` 數量相同的最長子陣列。把 `0` 當成 `−1`，就是「和為 0 的最長子陣列」：記錄每個前綴和最早出現的位置。

```python
def find_max_length(nums):
    first = {0: -1}
    s = best = 0
    for i, x in enumerate(nums):
        s += 1 if x == 1 else -1
        if s in first:
            best = max(best, i - first[s])
        else:
            first[s] = i
    return best
```

## 3. 差分陣列

**問題**：許多次「把 `[l, r]` 每個數都加 `v`」，最後才要看整個陣列。

差分陣列 `diff[i] = nums[i] − nums[i − 1]`。對 `[l, r]` 加 `v`，只會改變**兩個**相鄰差：`diff[l] += v`、`diff[r + 1] −= v`。最後對 `diff` 做前綴和就還原出 `nums`。

<array-viz data-id="diff-array"></array-viz>

```python
def apply_range_adds(n, updates):
    """updates 是 (l, r, v)：把 [l, r] 都加上 v。回傳最後的陣列（一開始全是 0）。"""
    diff = [0] * (n + 1)                     # 多一格給 r + 1 = n
    for l, r, v in updates:
        diff[l] += v
        diff[r + 1] -= v
    return list(accumulate(diff[:n]))
```

前綴和與差分互為逆運算：**差分的前綴和 = 原陣列；前綴和的差分 = 原陣列**。

### 例題 6：[1109. Corporate Flight Bookings](https://leetcode.com/problems/corporate-flight-bookings/)

`n` 個航班（編號 `1 … n`），每筆預訂 `[first, last, seats]` 代表這些航班都多訂了 `seats` 個座位，求每個航班的總座位數。編號從 1 開始，換成 0 開始就是上面的函式。

```python
def corp_flight_bookings(bookings, n):
    return apply_range_adds(n, [(f - 1, l - 1, s) for f, l, s in bookings])
```

### 例題 7：[1094. Car Pooling](https://leetcode.com/problems/car-pooling/)

車子往東開，`trips[i] = [人數, 上車點, 下車點]`，容量 `capacity`，能不能載完所有人？在上車點加人、下車點減人（下車點那一站人已經下車），任何位置的人數都不能超過容量。

```python
def car_pooling(trips, capacity):
    last = max(t for _, _, t in trips)
    diff = [0] * (last + 1)
    for people, start, end in trips:
        diff[start] += people
        diff[end] -= people                  # 在 end 下車，所以是 end 而不是 end + 1
    return all(load <= capacity for load in accumulate(diff))
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 前綴和 | 建立 O(n)，查詢 O(1) | O(n) |
| 子陣列計數（雜湊表） | O(n) | O(n) |
| 差分陣列 | 更新 O(1)，還原 O(n) | O(n) |

## 5. 常見錯誤

1. **索引差一**：`[l, r]` 的和是 `prefix[r + 1] − prefix[l]`，不是 `prefix[r] − prefix[l]`。
2. **雜湊表忘了放 `{0: 1}`**：從索引 0 開始的子陣列會漏數。
3. **負數取餘數**：C++ 的 `%` 會回傳負數。
4. **有負數還用滑動視窗**：改用前綴和＋雜湊表。
5. **差分陣列沒多開一格**：`r + 1` 可能等於 `n`。

## 練習

- [303](https://leetcode.com/problems/range-sum-query-immutable/)、[560](https://leetcode.com/problems/subarray-sum-equals-k/)、[974](https://leetcode.com/problems/subarray-sums-divisible-by-k/)、[523](https://leetcode.com/problems/continuous-subarray-sum/)、[525](https://leetcode.com/problems/contiguous-array/)、[1109](https://leetcode.com/problems/corporate-flight-bookings/)、[1094](https://leetcode.com/problems/car-pooling/)（本篇例題）
- [238. Product of Array Except Self](https://leetcode.com/problems/product-of-array-except-self/)：前綴積和後綴積
- [1248. Count Number of Nice Subarrays](https://leetcode.com/problems/count-number-of-nice-subarrays/)：把奇數當 1，就是 560
- 技巧課程：[區間和](/patterns/prefix-range)、[前綴和＋雜湊](/patterns/prefix-hash)、[差分陣列](/patterns/difference-array)

下一篇：[11-2 二維前綴和與二維差分](/articles/11/02_prefix_sum_2d)。
