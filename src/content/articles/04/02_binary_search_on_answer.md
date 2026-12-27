---
title: 04-2. 對答案二分搜尋
order: 2
description: 將最佳化問題轉換為具單調性的判斷問題，再於答案範圍內二分；涵蓋最小可行值、最小化最大值、最大化最小值與實數二分
tags:
  - 二分搜尋
  - 二分答案
  - 最小化最大值
date: '2026-12-06'
draft: false
---

# 對答案二分搜尋

部分問題難以直接求出最佳解，但**給定候選答案 `x` 時，容易判斷 `x` 是否可行**。若可行性對 `x` 具有單調性，即可在答案範圍內二分：

> 最佳化問題「求最小的 `x`」轉換為判斷問題「`x` 是否可行」與二分搜尋。

## 1. 解題步驟

1. **定出答案的範圍** `[lo, hi]`：`lo` 是最小可能值，`hi` 是必定可行的值。
2. **寫 `check(x)`**：判斷 `x` 可不可行，通常是一個 `O(n)` 的貪心模擬。
3. **確認單調性**，用[找第一個真](/articles/04/00_introduction)的模板：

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

求「最小的可行 `x`」：條件就是 `check(x)`，在 `[lo, hi + 1)` 找第一個真。
求「最大的可行 `x`」：可行的是前面一段（真…真假…假），找**第一個不可行**的位置再減 1。

總時間 = `O(check 的成本 × log(範圍大小))`。

## 2. 求最小可行值

### 例題 1：[875. Koko Eating Bananas](https://leetcode.com/problems/koko-eating-bananas/)

`piles[i]` 是第 `i` 堆的香蕉數。Koko 每小時選一堆吃 `k` 根（不夠 `k` 根就吃完那堆，剩下時間不吃別堆）。求在 `h` 小時內吃完的最小速度 `k`。

- 速度 `k` 時，第 `i` 堆要 `⌈piles[i] / k⌉` 小時，總時數隨 `k` 增加而**不增加**——速度越快越容易吃完，單調。
- 範圍：最慢 1，最快 `max(piles)`（每小時吃完一整堆，必定可行，因為題目保證 `h ≥ 堆數`）。

<array-viz data-id="binary-answer"></array-viz>

```python
def min_eating_speed(piles, h):
    def can(k):
        return sum((p + k - 1) // k for p in piles) <= h     # (p + k − 1) // k 就是 ⌈p / k⌉
    return first_true(1, max(piles), can)
```

這裡用 `[1, max(piles))` 就夠了：如果所有比 `max(piles)` 小的速度都不行，`first_true` 回傳 `max(piles)`，而它必定可行。

C++ 版本：

```cpp
int minEatingSpeed(const vector<int>& piles, int h) {
    auto can = [&](long long k) {
        long long hours = 0;
        for (int p : piles) hours += (p + k - 1) / k;
        return hours <= h;
    };
    long long lo = 1, hi = *max_element(piles.begin(), piles.end());
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;
        if (can(mid)) hi = mid;
        else lo = mid + 1;
    }
    return (int)lo;
}
```

### 例題 2：[1011. Capacity To Ship Packages Within D Days](https://leetcode.com/problems/capacity-to-ship-packages-within-d-days/)

包裹必須**依序**裝船，每天的載重不能超過船的容量。求能在 `days` 天內運完的最小容量。

`check(cap)`：貪心地一天裝到不能再裝為止，數需要幾天。容量越大，天數越少，單調。範圍：至少要裝得下最重的包裹 `max(weights)`，最多一天全裝 `sum(weights)`。

```python
def ship_within_days(weights, days):
    def days_needed(cap):
        count, load = 1, 0
        for w in weights:
            if load + w > cap:
                count += 1                   # 裝不下了，換下一天
                load = 0
            load += w
        return count
    return first_true(max(weights), sum(weights), lambda cap: days_needed(cap) <= days)
```

### 例題 3：[1482. Minimum Number of Days to Make m Bouquets](https://leetcode.com/problems/minimum-number-of-days-to-make-m-bouquets/)

`bloom_day[i]` 是第 `i` 朵花開的日子。每束花需要**相鄰**的 `k` 朵已開的花，求做出 `m` 束花的最少天數，做不到回傳 `-1`。

天數越多，開的花越多，能做的束數越多，單調。做不到的情況：花的總數不夠 `m × k`。

```python
def min_days(bloom_day, m, k):
    if m * k > len(bloom_day):
        return -1

    def bouquets(day):
        made = run = 0
        for b in bloom_day:
            run = run + 1 if b <= day else 0
            if run == k:
                made += 1
                run = 0
        return made

    return first_true(min(bloom_day), max(bloom_day), lambda d: bouquets(d) >= m)
```

## 3. 最小化最大值

### 例題 4：[410. Split Array Largest Sum](https://leetcode.com/problems/split-array-largest-sum/)

把非負整數陣列分成 `k` 個**連續**的非空子陣列，讓「各段總和的最大值」最小。

這和 1011 是同一題：「各段總和上限為 `limit` 時，最少要分幾段？」段數 ≤ `k` 就可行（段數比 `k` 少時，把某段再切開不會讓最大值變大）。

```python
def split_array(nums, k):
    def pieces(limit):
        count, s = 1, 0
        for x in nums:
            if s + x > limit:
                count += 1
                s = 0
            s += x
        return count
    return first_true(max(nums), sum(nums), lambda limit: pieces(limit) <= k)
```

「最小化最大值」幾乎都是這個樣子：**猜一個上限，貪心地檢查能不能做到**。

## 4. 最大化最小值

### 例題 5：[1552. Magnetic Force Between Two Balls](https://leetcode.com/problems/magnetic-force-between-two-balls/)

`position` 是籃子的位置，要放 `m` 顆球，讓**任兩顆球之間的最小距離**最大。

`check(d)`：「最小距離至少 `d`」做不做得到？排序後貪心：第一顆放最左邊，之後每次放在距離上一顆至少 `d` 的第一個籃子。`d` 越大越難，可行的是前面一段——找**第一個不可行**的 `d`，減 1。

```python
def max_distance(position, m):
    pos = sorted(position)

    def can(d):
        count, last = 1, pos[0]
        for p in pos[1:]:
            if p - last >= d:
                count += 1
                last = p
        return count >= m

    hi = pos[-1] - pos[0] + 1                # 第一個不可能的距離一定 ≤ 這個值
    return first_true(1, hi, lambda d: not can(d)) - 1
```

## 5. 實數範圍的二分

### 例題 6：[774. Minimize Max Distance to Gas Station](https://leetcode.com/problems/minimize-max-distance-to-gas-station/)（會員題）

數線上有加油站 `stations`（已排序），再加 `k` 個新的加油站，讓相鄰加油站的最大距離最小。答案是實數。

`check(D)`：每個間隔 `gap` 至少要加 `⌈gap / D⌉ − 1` 個站，總數 ≤ `k` 就可行。實數二分不用處理 `+1`，固定迭代次數（例如 100 次，每次範圍減半，精度遠超過需要）即可。

```python
import math


def minmax_gas_dist(stations, k):
    gaps = [b - a for a, b in zip(stations, stations[1:])]

    def can(d):
        return sum(math.ceil(g / d) - 1 for g in gaps) <= k

    lo, hi = 0.0, max(gaps)
    for _ in range(100):
        mid = (lo + hi) / 2
        if can(mid):
            hi = mid
        else:
            lo = mid
    return hi
```

## 6. 適用性檢查

1. 題目問「最小的／最大的某個值」，而且**給定這個值時，判斷能不能做到容易**。
2. 有單調性：值越大越容易（或越難）做到。
3. 答案在一個已知的範圍裡（整數或實數）。

關鍵字：「最小化最大值」「最大化最小值」「至少」「至多」「最少需要多少」。

## 7. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 最小可行值、最小化最大值 | O(n log R) | O(1) |
| 最大化最小值（需先排序） | O(n log n + n log R) | O(1)（不含排序） |
| 實數範圍 | O(n · 迭代次數) | O(1) |

`R` 為答案範圍的大小，並假設每次判斷為 O(n)。

## 8. 常見錯誤

1. **範圍不包含答案**：410 的下界要是 `max(nums)`（每段至少要裝得下最大的數），不是 0。
2. **`check` 的方向和模板顛倒**：最大化問題要找「第一個不可行」再減 1。
3. **天花板除法寫成 `p // k + 1`**：整除時會多 1。用 `(p + k − 1) // k`。
4. **C++ 的總和溢位**：總時數、總和用 `long long`。
5. **實數二分用 `while hi − lo > eps`**：`eps` 選不好會無窮迴圈或精度不夠；固定次數最安全。

## 練習

- [875](https://leetcode.com/problems/koko-eating-bananas/)、[1011](https://leetcode.com/problems/capacity-to-ship-packages-within-d-days/)、[1482](https://leetcode.com/problems/minimum-number-of-days-to-make-m-bouquets/)、[410](https://leetcode.com/problems/split-array-largest-sum/)、[1552](https://leetcode.com/problems/magnetic-force-between-two-balls/)、[774](https://leetcode.com/problems/minimize-max-distance-to-gas-station/)（本篇例題）
- [1283. Find the Smallest Divisor Given a Threshold](https://leetcode.com/problems/find-the-smallest-divisor-given-a-threshold/)：和 875 幾乎一樣
- [1760. Minimum Limit of Balls in a Bag](https://leetcode.com/problems/minimum-limit-of-balls-in-a-bag/)：猜上限，算要切幾次
- [778. Swim in Rising Water](https://leetcode.com/problems/swim-in-rising-water/)：[網格版本](/articles/07/04_shortest_path)
- 技巧課程：[最小可行值](/patterns/answer-min)、[最大可行值](/patterns/answer-max)

下一篇：[04-3 第 k 個元素](/articles/04/03_kth_element)。
