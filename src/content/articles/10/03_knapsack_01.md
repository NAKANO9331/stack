---
title: 10-3. 0-1 背包
order: 3
description: 由二維表格推導一維滾動陣列與倒序更新的必要性，並將分割等和子集合、目標和、最後一塊石頭與一和零轉換為背包問題
tags:
  - 動態規劃
  - 背包問題
  - 0-1 背包
date: '2026-12-06'
draft: false
---

# 0-1 背包

**問題**：`n` 個物品，第 `i` 個重 `w[i]`、價值 `v[i]`。背包容量 `W`，每個物品**最多拿一次**，求最大總價值。

暴力是列舉 `2ⁿ` 種選法。DP 的觀察：決定是否選取第 `i` 個物品時，只需要知道已使用的容量，不需要知道選取了哪些物品。

## 1. 二維表格

`dp[i][c]` = **只考慮前 `i` 個物品、容量為 `c`** 時的最大價值。第 `i` 個物品（索引 `i − 1`）：

- 不拿：`dp[i − 1][c]`。
- 拿（要裝得下）：`dp[i − 1][c − w] + v`。

<array-viz data-id="dp-knapsack"></array-viz>

```python
def knapsack_2d(weights, values, cap):
    n = len(weights)
    dp = [[0] * (cap + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = weights[i - 1], values[i - 1]
        for c in range(cap + 1):
            dp[i][c] = dp[i - 1][c]
            if c >= w:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - w] + v)
    return dp[n][cap]
```

時間 `O(n × W)`，空間 `O(n × W)`。

## 2. 一維滾動陣列：容量由大到小更新

每一列只用到上一列，所以只留一列。關鍵在**容量要從大到小**：

```python
def knapsack(weights, values, cap):
    dp = [0] * (cap + 1)
    for w, v in zip(weights, values):
        for c in range(cap, w - 1, -1):      # 倒著跑
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[cap]
```

**由大到小更新的原因**：算 `dp[c]` 時要用「上一列」的 `dp[c − w]`。從大到小跑時，`dp[c − w]` 還沒被這一輪更新，仍然是上一列的值。如果從小到大跑，`dp[c − w]` 已經是「這一列」的值——代表**這個物品已經拿過一次**，再拿一次就變成可以重複拿了（那是[完全背包](/articles/10/04_knapsack_unbounded)）。

C++ 版本：

```cpp
int knapsack(const vector<int>& w, const vector<int>& v, int cap) {
    vector<int> dp(cap + 1, 0);
    for (size_t i = 0; i < w.size(); i++)
        for (int c = cap; c >= w[i]; c--)
            dp[c] = max(dp[c], dp[c - w[i]] + v[i]);
    return dp[cap];
}
```

## 3. 三種問題形式

背包框架可以問不同的問題，差別只在 `dp` 的意義和合併方式：

| 問什麼 | `dp[c]` 的意思 | 初始值 | 合併 |
|---|---|---|---|
| 最大價值 | 容量**不超過** c 的最大價值 | 全 0 | `max` |
| 能不能恰好組成 | 能不能**恰好**組成 c | `dp[0] = True`，其他 False | `or` |
| 有幾種方法 | **恰好**組成 c 的方法數 | `dp[0] = 1`，其他 0 | `+` |

## 4. 例題

### 例題 1：[416. Partition Equal Subset Sum](https://leetcode.com/problems/partition-equal-subset-sum/)

能不能把陣列分成總和相等的兩組？總和是奇數必定不行；否則問題變成「能不能選出一些數，**恰好**組成總和的一半」。

```python
def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False
    target = total // 2
    dp = [False] * (target + 1)
    dp[0] = True
    for x in nums:
        for c in range(target, x - 1, -1):
            dp[c] = dp[c] or dp[c - x]
    return dp[target]
```

### 例題 2：[494. Target Sum](https://leetcode.com/problems/target-sum/)

每個數前面放 `+` 或 `−`，有幾種方式讓總和等於 `target`？

設放 `+` 的數總和是 `P`、放 `−` 的是 `N`：`P − N = target`、`P + N = total`，所以 `P = (total + target) / 2`。問題變成「選出一些數，恰好組成 `P` 的方法數」。`total + target` 是奇數或負數就是 0 種。

```python
def find_target_sum_ways(nums, target):
    total = sum(nums)
    if (total + target) % 2 or total + target < 0:
        return 0
    p = (total + target) // 2
    dp = [0] * (p + 1)
    dp[0] = 1
    for x in nums:
        for c in range(p, x - 1, -1):
            dp[c] += dp[c - x]
    return dp[p]
```

（`nums` 裡有 0 時也正確：0 可以放 `+` 或 `−`，`dp[c] += dp[c]` 恰好讓方法數加倍。）

### 例題 3：[1049. Last Stone Weight II](https://leetcode.com/problems/last-stone-weight-ii/)

每次選兩顆石頭相撞，重的減去輕的；最後剩下的石頭最小可能多重？

把石頭分成兩堆，最後的重量就是兩堆的差（每次相撞相當於把一顆放進另一堆）。要讓差最小，就是讓其中一堆**盡量接近總和的一半而不超過**。

```python
def last_stone_weight_ii(stones):
    total = sum(stones)
    half = total // 2
    dp = [False] * (half + 1)
    dp[0] = True
    for x in stones:
        for c in range(half, x - 1, -1):
            dp[c] = dp[c] or dp[c - x]
    best = max(c for c in range(half + 1) if dp[c])
    return total - 2 * best
```

### 例題 4：[474. Ones and Zeroes](https://leetcode.com/problems/ones-and-zeroes/)

每個二進位字串有一些 `0` 和 `1`，最多選幾個字串，使得總共的 `0` 不超過 `m`、`1` 不超過 `n`？

**兩種容量**的背包：`dp[i][j]` = 用 `i` 個 0、`j` 個 1 最多能選幾個字串。兩個維度都要由大到小更新。

```python
def find_max_form(strs, m, n):
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for s in strs:
        zeros, ones = s.count('0'), s.count('1')
        for i in range(m, zeros - 1, -1):
            for j in range(n, ones - 1, -1):
                dp[i][j] = max(dp[i][j], dp[i - zeros][j - ones] + 1)
    return dp[m][n]
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 二維表格 | O(nW) | O(nW) |
| 一維滾動陣列 | O(nW) | O(W) |
| 兩種容量限制（m、n）與 k 個物品 | O(k · mn) | O(mn) |

## 6. 常見錯誤

1. **一維陣列容量由小到大更新**：同一個物品會被重複選取，變成完全背包。
2. **「最大價值」和「恰好組成」的初始值混用**：恰好組成要把 `dp[0]` 以外都設成「不可能」。
3. **目標和沒有檢查 `(total + target)` 的奇偶與正負**：會算出錯誤的 `p`。
4. **把背包的兩層迴圈對調**（容量在外、物品在內）：在 0-1 背包裡會出錯；在完全背包裡則代表「排列」而非「組合」（見下一篇）。
5. **容量很大時硬開陣列**：`W` 到 10⁹ 時表格放不下，要換別的方法（例如以價值為狀態，或折半列舉）。

## 練習

- [416](https://leetcode.com/problems/partition-equal-subset-sum/)、[494](https://leetcode.com/problems/target-sum/)、[1049](https://leetcode.com/problems/last-stone-weight-ii/)、[474](https://leetcode.com/problems/ones-and-zeroes/)（本篇例題）
- [2915. Length of the Longest Subsequence That Sums to Target](https://leetcode.com/problems/length-of-the-longest-subsequence-that-sums-to-target/)：恰好組成，最大化個數
- 技巧課程：[背包](/patterns/knapsack)

下一篇：[10-4 完全背包](/articles/10/04_knapsack_unbounded)。
