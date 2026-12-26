---
title: 11-6. 樹狀陣列與線段樹
order: 6
description: 陣列會被修改、又要查區間和或區間最值時，前綴和不夠用；樹狀陣列用 lowbit 在 O(log n) 內完成單點修改與前綴和，線段樹則能處理任何可合併的區間運算；附座標壓縮與逆序對類題目
tags:
  - 樹狀陣列
  - 線段樹
  - Fenwick Tree
  - 座標壓縮
date: '2026-12-06'
draft: false
---

# 樹狀陣列與線段樹

[前綴和](/articles/11/01_prefix_sum)讓區間和 `O(1)`，但只要修改一個數，整個前綴和都要重算，`O(n)`。如果**修改和查詢交錯很多次**，需要兩者都快的結構：

| | 單點修改 | 區間和 | 區間最值 | 程式長度 |
|---|---|---|---|---|
| 普通陣列 | O(1) | O(n) | O(n) | — |
| 前綴和 | O(n) | O(1) | — | 短 |
| 樹狀陣列（BIT） | O(log n) | O(log n) | 一般不行 | **很短** |
| 線段樹 | O(log n) | O(log n) | O(log n) | 長一點 |

## 1. 樹狀陣列（Fenwick Tree）

`lowbit(i) = i & (−i)`：`i` 的二進位中最低位的 1 代表的值（例如 `lowbit(12) = lowbit(1100₂) = 4`）。

樹狀陣列從 **1** 開始編號，`tree[i]` 存 `nums` 中 **`(i − lowbit(i), i]` 這一段的和**。

- **前綴和** `query(i)`：`tree[i]` 管了最後 `lowbit(i)` 個數，剩下的前 `i − lowbit(i)` 個再繼續查：`i −= lowbit(i)`，直到 0。
- **單點加值** `add(i, v)`：所有「管到 `i`」的格子都要加。從 `i` 開始，`i += lowbit(i)` 就跳到下一個管到它的格子。

兩者都最多跳 `log n` 次（每次去掉或進位一個最低位的 1）。

<array-viz data-id="fenwick"></array-viz>

```python
class BIT:
    def __init__(self, n):
        self.n = n
        self.tree = [0] * (n + 1)

    def add(self, i, v):
        """nums[i] += v（i 從 1 開始）。"""
        while i <= self.n:
            self.tree[i] += v
            i += i & -i

    def query(self, i):
        """nums[1] + … + nums[i]。"""
        s = 0
        while i > 0:
            s += self.tree[i]
            i -= i & -i
        return s

    def range_sum(self, l, r):
        """nums[l] + … + nums[r]（都從 1 開始）。"""
        return self.query(r) - self.query(l - 1)
```

C++ 版本：

```cpp
struct BIT {
    int n;
    vector<long long> t;
    BIT(int n) : n(n), t(n + 1, 0) {}
    void add(int i, long long v) { for (; i <= n; i += i & -i) t[i] += v; }
    long long query(int i) const { long long s = 0; for (; i > 0; i -= i & -i) s += t[i]; return s; }
    long long rangeSum(int l, int r) const { return query(r) - query(l - 1); }
};
```

### 例題 1：[307. Range Sum Query - Mutable](https://leetcode.com/problems/range-sum-query-mutable/)

支援 `update(i, val)`（把 `nums[i]` 改成 `val`）和 `sumRange(l, r)`。「改成」= 加上「新值 − 舊值」，所以要另外記住目前的值。題目的索引從 0 開始，傳進 BIT 時 `+1`。

```python
class NumArrayMutable:
    def __init__(self, nums):
        self.nums = list(nums)
        self.bit = BIT(len(nums))
        for i, x in enumerate(nums):
            self.bit.add(i + 1, x)

    def update(self, index, val):
        self.bit.add(index + 1, val - self.nums[index])
        self.nums[index] = val

    def sum_range(self, left, right):
        return self.bit.range_sum(left + 1, right + 1)
```

## 2. 樹狀陣列 + 座標壓縮：數「比我小的」

樹狀陣列也可以當成「**每個值出現幾次**」的計數器：`add(值, 1)` 表示看到一個這個值，`query(x)` 就是「目前 ≤ x 的有幾個」。值的範圍很大時，先把所有出現的值排序、換成名次（**座標壓縮**）。

### 例題 2：[315. Count of Smaller Numbers After Self](https://leetcode.com/problems/count-of-smaller-numbers-after-self/)

對每個位置，求它**右邊**比它小的數有幾個。從右往左掃，掃到 `x` 時，BIT 裡是「`x` 右邊所有的數」，查「`< x` 的有幾個」，再把 `x` 加進去。

```python
def count_smaller(nums):
    ranks = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}    # 座標壓縮，名次從 1 開始
    bit = BIT(len(ranks))
    out = []
    for x in reversed(nums):
        out.append(bit.query(ranks[x] - 1))                        # 嚴格小於 x
        bit.add(ranks[x], 1)
    return out[::-1]
```

### 例題 3：[493. Reverse Pairs](https://leetcode.com/problems/reverse-pairs/)

數 `i < j` 且 `nums[i] > 2 × nums[j]` 的對數。從左往右掃，掃到 `nums[j]` 時，問「之前有幾個數 `> 2 × nums[j]`」。要查的值 `2 × nums[j]` 不一定在陣列裡，所以壓縮時把它們也放進去。

```python
import bisect


def reverse_pairs(nums):
    vals = sorted(set(nums) | {2 * x for x in nums})
    bit = BIT(len(vals))
    total = 0
    for i, x in enumerate(nums):
        k = bisect.bisect_right(vals, 2 * x)                       # ≤ 2x 的值有幾種 → 名次 ≤ k
        total += i - bit.query(k)                                  # 之前的數中 > 2x 的
        bit.add(bisect.bisect_left(vals, x) + 1, 1)
    return total
```

（這兩題也都能用合併排序在 `O(n log n)` 內解決。）

## 3. 線段樹

樹狀陣列的查詢依賴「**可以相減**」（區間和 = 兩個前綴和相減）。最大值、最小值不能相減，就需要**線段樹**：

- 每個節點管一段區間，存這段的答案（和、最小值、最大值……）。
- 根管整個陣列，每個節點把區間對半分給兩個子節點。
- **查詢** `[l, r]`：把它拆成 `O(log n)` 個完整的節點區間，合併它們的答案。
- **單點修改**：改葉節點，再沿路往上重新合併，`O(log n)`。

只要運算滿足**結合律**（和、最小值、最大值、gcd……），線段樹都能處理。下面是**由下而上**的寫法，程式短，`op` 可以換成任何結合運算：

```python
class SegmentTree:
    def __init__(self, nums, op=min, identity=float('inf')):
        self.n = len(nums)
        self.op, self.e = op, identity
        self.t = [identity] * self.n + list(nums)      # 葉節點放在 t[n .. 2n − 1]
        for i in range(self.n - 1, 0, -1):
            self.t[i] = op(self.t[2 * i], self.t[2 * i + 1])

    def update(self, i, value):
        """nums[i] = value（i 從 0 開始）。"""
        i += self.n
        self.t[i] = value
        while i > 1:
            i //= 2
            self.t[i] = self.op(self.t[2 * i], self.t[2 * i + 1])

    def query(self, l, r):
        """op(nums[l], …, nums[r])（含兩端）。"""
        res_left, res_right = self.e, self.e
        l += self.n
        r += self.n + 1
        while l < r:
            if l & 1:
                res_left = self.op(res_left, self.t[l])
                l += 1
            if r & 1:
                r -= 1
                res_right = self.op(self.t[r], res_right)
            l //= 2
            r //= 2
        return self.op(res_left, res_right)
```

`res_left` 和 `res_right` 分開累積、最後才合併，是為了讓**不可交換**的運算（例如字串串接、矩陣乘法）也正確。

C++ 版本（區間最小值）：

```cpp
struct SegTree {
    int n;
    vector<int> t;
    SegTree(const vector<int>& a) : n(a.size()), t(2 * a.size(), INT_MAX) {
        for (int i = 0; i < n; i++) t[n + i] = a[i];
        for (int i = n - 1; i > 0; i--) t[i] = min(t[2 * i], t[2 * i + 1]);
    }
    void update(int i, int v) {
        for (t[i += n] = v; i > 1; i /= 2) t[i / 2] = min(t[i], t[i ^ 1]);
    }
    int query(int l, int r) {                  // [l, r]
        int res = INT_MAX;
        for (l += n, r += n + 1; l < r; l /= 2, r /= 2) {
            if (l & 1) res = min(res, t[l++]);
            if (r & 1) res = min(res, t[--r]);
        }
        return res;
    }
};
```

需要「**區間修改**」（例如把 `[l, r]` 都加 `v`）時，要用帶**懶標記**的線段樹，見 [11-7](/articles/11/07_segment_tree)。

## 4. 怎麼選

- 只要單點修改＋區間**和**（或前綴計數）→ **樹狀陣列**，最短。
- 區間**最值**、gcd，或其他不能相減的運算 → **線段樹**。
- 區間修改＋區間查詢 → 帶懶標記的線段樹。
- 陣列不會變 → 前綴和就夠了（最值可以用稀疏表）。

## 5. 常見錯誤

1. **樹狀陣列從 0 開始編號**：`lowbit(0) = 0`，`add(0, v)` 會無窮迴圈。一定要從 1 開始。
2. **「改成」和「加上」搞混**：`update` 要加的是差值。
3. **座標壓縮後查詢的邊界**：「嚴格小於 x」是 `query(rank(x) − 1)`；查不在陣列裡的值要用二分搜尋找名次。
4. **線段樹的單位元選錯**：最小值的單位元是 +∞，和是 0，最大值是 −∞。
5. **線段樹查詢的右端點**：上面的寫法把 `[l, r]` 轉成左閉右開 `[l, r + 1)`。

## 練習

- [307](https://leetcode.com/problems/range-sum-query-mutable/)、[315](https://leetcode.com/problems/count-of-smaller-numbers-after-self/)、[493](https://leetcode.com/problems/reverse-pairs/)（本篇例題）
- [327. Count of Range Sum](https://leetcode.com/problems/count-of-range-sum/)：前綴和＋樹狀陣列（或合併排序）
- [1649. Create Sorted Array through Instructions](https://leetcode.com/problems/create-sorted-array-through-instructions/)：同時查「比我小」和「比我大」的個數
- [2407. Longest Increasing Subsequence II](https://leetcode.com/problems/longest-increasing-subsequence-ii/)：以值為索引的線段樹求區間最大值

下一篇：[11-7 線段樹進階](/articles/11/07_segment_tree)。
