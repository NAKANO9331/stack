---
title: 10-11. 動態規劃的最佳化方法
order: 11
description: 以滾動陣列降低空間、以二分搜尋將 LIS 降為 O(n log n)、預先計算轉移成本，並說明最佳化的時機
tags:
  - 動態規劃
  - DP 最佳化
  - LIS
  - 二分搜尋
date: '2026-12-06'
draft: false
---

# 動態規劃的最佳化方法

先完成**正確**的 DP，再依瓶頸選擇最佳化方法：

- **空間太大** → 滾動陣列。
- **狀態太多** → 重新定義狀態，或交換「狀態」和「值」的角色。
- **轉移太慢** → 單調佇列（[上一篇](/articles/10/10_dp_with_sliding_window)）、二分搜尋、前綴和、預先計算。

## 1. 滾動陣列

如果 `dp[i]` 只依賴 `dp[i − 1]`（或前幾列），就不需要整張表。前面已經用過許多次：

| 依賴 | 留下 | 例子 |
|---|---|---|
| 前兩個數 | 兩個變數 | 爬樓梯、打家劫舍 |
| 上一列 | 一個一維陣列 | 背包、網格路徑 |
| 上一列和左上角 | 一維陣列＋一個變數 | LCS、編輯距離 |

注意事項：一維陣列更新的**方向**決定了讀到的是「舊值」還是「新值」（0-1 背包由大到小更新、完全背包正著跑）。

## 2. 最長遞增子序列：O(n log n)

[10-1](/articles/10/01_one_dimensional_dp) 的 LIS 是 `O(n²)`。換個狀態定義：

> `tails[k]` = 所有**長度為 `k + 1`** 的遞增子序列中，**結尾最小**的那個結尾值。

結尾越小，後面越容易接數字，所以只要記最小的結尾。`tails` 必定是**嚴格遞增**的（長度 `k + 1` 的子序列去掉最後一個，就是一個結尾更小的長度 `k` 子序列）。

處理新數 `x`：

- 如果 `x` 比所有 `tails` 都大，它可以接在最長的後面，`tails.append(x)`。
- 否則找第一個 `≥ x` 的位置，用 `x` 取代它（同樣長度，結尾變小了）。

「找第一個 `≥ x`」就是[二分搜尋](/articles/04/00_introduction)的 lower_bound。

```python
import bisect


def length_of_lis_fast(nums):
    tails = []
    for x in nums:
        i = bisect.bisect_left(tails, x)     # 第一個 >= x 的位置
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)
```

注意 `tails` **不是**一個真的 LIS，它只保證長度正確。

C++ 版本：

```cpp
int lengthOfLIS(const vector<int>& nums) {
    vector<int> tails;
    for (int x : nums) {
        auto it = lower_bound(tails.begin(), tails.end(), x);
        if (it == tails.end()) tails.push_back(x);
        else *it = x;
    }
    return tails.size();
}
```

**變形**：非嚴格遞增（可以相等）就把 `bisect_left` 換成 `bisect_right`（找第一個 `> x`）。

### 例題 1：[1964. Find the Longest Valid Obstacle Course at Each Position](https://leetcode.com/problems/find-the-longest-valid-obstacle-course-at-each-position/)

對每個位置 `i`，求以 `obstacles[i]` 結尾的最長**非嚴格遞增**子序列長度。插入的位置 `+ 1` 就是答案。

```python
def longest_obstacle_course(obstacles):
    tails, out = [], []
    for x in obstacles:
        i = bisect.bisect_right(tails, x)    # 可以相等
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
        out.append(i + 1)
    return out
```

### 例題 2：[354. Russian Doll Envelopes](https://leetcode.com/problems/russian-doll-envelopes/)

信封 `(w, h)` 要嚴格比另一個大（寬、高都更大）才能套進去，最多能套幾層？

按寬度遞增排序後，問題變成高度的 LIS。但**寬度相同的信封不能互套**——技巧是寬度相同時**高度遞減**排序，這樣同寬的信封在高度序列裡是遞減的，不會被選進同一個遞增子序列。

```python
def max_envelopes(envelopes):
    envelopes = sorted(envelopes, key=lambda e: (e[0], -e[1]))
    return length_of_lis_fast([h for _, h in envelopes])
```

## 3. 預先計算轉移成本

### 例題 3：[1478. Allocate Mailboxes](https://leetcode.com/problems/allocate-mailboxes/)

`houses` 是房子的位置，要放 `k` 個郵筒，每間房子到最近郵筒的距離總和最小是多少？

排序後，每個郵筒負責一段**連續**的房子。一段房子放一個郵筒，最好放在**中位數**的位置。

- `cost[l][r]` = 房子 `l … r` 共用一個郵筒的最小距離和。用 `cost[l][r] = cost[l + 1][r − 1] + houses[r] − houses[l]` 在 `O(n²)` 內全部算好（兩端的房子到中位數的距離和，等於它們之間的距離）。
- `dp[j][i]` = 前 `i` 間房子用 `j` 個郵筒的最小成本 = `min over p of dp[j − 1][p] + cost[p][i − 1]`。

```python
def min_distance_mailboxes(houses, k):
    h = sorted(houses)
    n = len(h)
    cost = [[0] * n for _ in range(n)]
    for l in range(n - 1, -1, -1):
        for r in range(l + 1, n):
            cost[l][r] = cost[l + 1][r - 1] + h[r] - h[l]
    INF = float('inf')
    dp = [[INF] * (n + 1) for _ in range(k + 1)]
    dp[0][0] = 0
    for j in range(1, k + 1):
        for i in range(1, n + 1):
            dp[j][i] = min(dp[j - 1][p] + cost[p][i - 1] for p in range(i))
    return dp[k][n]
```

如果每次轉移都重新算一段的成本，會多一個 `O(n)` 的因子；預先算好就是 `O(1)` 查表。

## 4. 最佳化的時機

先估算：`狀態數 × 每個狀態的轉移成本`。一般經驗（Python 大約每秒 10⁷ 次簡單運算，C++ 約 10⁸～10⁹）：

| 狀態數 × 轉移 | 可行性 |
|---|---|
| ≤ 10⁶ | 都沒問題 |
| 10⁷ | Python 可能逾時，C++ 可行 |
| ≥ 10⁸ | 需要最佳化或換方法 |

更進階的最佳化（斜率最佳化、四邊形不等式、分治最佳化）適用於特定形式的轉移，面試很少考，這裡不展開。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 滾動陣列 | 不變 | 降低一個維度 |
| 最長遞增子序列（二分搜尋） | O(n log n) | O(n) |

## 6. 常見錯誤

1. **以為 LIS 的 `tails` 就是答案序列**：它只代表長度。
2. **嚴格與非嚴格遞增用錯 bisect**：`bisect_left` 對應嚴格，`bisect_right` 對應非嚴格。
3. **354 題同寬的信封沒有反向排序**：會把同寬的信封算成可以互套。
4. **滾動陣列時覆蓋了還要用的舊值**。
5. **還沒寫對就急著最佳化**：先用小資料和暴力對照，確認正確再改。

## 練習

- [300](https://leetcode.com/problems/longest-increasing-subsequence/)、[1964](https://leetcode.com/problems/find-the-longest-valid-obstacle-course-at-each-position/)、[354](https://leetcode.com/problems/russian-doll-envelopes/)、[1478](https://leetcode.com/problems/allocate-mailboxes/)（本篇例題）
- [673. Number of Longest Increasing Subsequence](https://leetcode.com/problems/number-of-longest-increasing-subsequence/)：O(n²) 時同時記長度和個數
- [1671. Minimum Number of Removals to Make Mountain Array](https://leetcode.com/problems/minimum-number-of-removals-to-make-mountain-array/)：左右各做一次 LIS

下一篇：[10-12 數位動態規劃](/articles/10/12_digit_dp)。
