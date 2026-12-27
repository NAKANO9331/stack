---
title: 10-7. 狀態壓縮動態規劃
order: 7
description: 以整數的位元表示已使用的元素，將排列的 n! 種狀態降為 2ⁿ；應用於指派問題、劃分為 k 個相等子集合與旅行推銷員
tags:
  - 動態規劃
  - 狀態壓縮
  - 位元運算
  - 旅行推銷員
date: '2026-12-06'
draft: false
---

# 狀態壓縮動態規劃

部分問題的暴力解需要列舉 `n!` 種**排列**，但決定下一步時只需要知道**已使用的元素集合**，不需要知道使用順序。此集合以 `n` 位元的整數 `mask` 表示，第 `i` 位為 1 代表第 `i` 個元素已使用。

狀態數從 `n!` 降到 `2ⁿ`。`n = 20` 時 `2²⁰ ≈ 10⁶`，可以接受；`n!` 則完全不可能。看到 **`n ≤ 20` 左右**時，應考慮狀態壓縮。

位元操作速查（詳見[位元運算章](/articles/09/01_bitwise_operations)）：

| 操作 | 寫法 |
|---|---|
| 第 i 個在不在集合裡 | `mask >> i & 1` |
| 把第 i 個加入 | `mask \| (1 << i)` |
| 全集 | `(1 << n) − 1` |
| 集合大小 | `bin(mask).count('1')`（Python 3.10+ 可用 `mask.bit_count()`） |

## 1. 逐一分配：dp[mask]

### 例題 1：[1879. Minimum XOR Sum of Two Arrays](https://leetcode.com/problems/minimum-xor-sum-of-two-arrays/)

把 `nums2` 重新排列，讓 `Σ (nums1[i] XOR nums2[i])` 最小。（等價於：`n` 個工人、`n` 個工作的**指派問題**。）

依序替 `nums1[0], nums1[1], …` 分配。`dp[mask]` = `nums2` 中 `mask` 這些已經被分配出去時的最小總和。被分配的個數 `k = popcount(mask)`，下一個要分配的就是 `nums1[k]`。

```python
def minimum_xor_sum(nums1, nums2):
    n = len(nums1)
    INF = float('inf')
    dp = [INF] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        if dp[mask] == INF:
            continue
        k = bin(mask).count('1')             # 下一個要分配的是 nums1[k]
        if k == n:
            continue
        for j in range(n):
            if not mask >> j & 1:
                new = mask | (1 << j)
                dp[new] = min(dp[new], dp[mask] + (nums1[k] ^ nums2[j]))
    return dp[(1 << n) - 1]
```

時間 `O(2ⁿ × n)`。`mask` 從小到大跑就是正確的順序：加入元素後的 `mask` 必定更大。

C++ 版本：

```cpp
int minimumXORSum(const vector<int>& a, const vector<int>& b) {
    int n = a.size();
    vector<int> dp(1 << n, INT_MAX);
    dp[0] = 0;
    for (int mask = 0; mask < (1 << n); mask++) {
        if (dp[mask] == INT_MAX) continue;
        int k = __builtin_popcount(mask);
        if (k == n) continue;
        for (int j = 0; j < n; j++)
            if (!(mask >> j & 1))
                dp[mask | 1 << j] = min(dp[mask | 1 << j], dp[mask] + (a[k] ^ b[j]));
    }
    return dp[(1 << n) - 1];
}
```

### 例題 2：[526. Beautiful Arrangement](https://leetcode.com/problems/beautiful-arrangement/)

`1 … n` 的排列中，第 `i` 個位置（從 1 開始）放的數 `x` 滿足 `x % i == 0` 或 `i % x == 0`，這樣的排列有幾個？同樣依位置逐一放，`dp[mask]` = 用掉 `mask` 這些數、填好前 `popcount(mask)` 個位置的方法數。

```python
def count_arrangement(n):
    dp = [0] * (1 << n)
    dp[0] = 1
    for mask in range(1 << n):
        pos = bin(mask).count('1') + 1       # 下一個位置（從 1 開始）
        if pos > n:
            continue
        for x in range(1, n + 1):
            bit = 1 << (x - 1)
            if not mask & bit and (x % pos == 0 or pos % x == 0):
                dp[mask | bit] += dp[mask]
    return dp[(1 << n) - 1]
```

## 2. 子集合的可行性

### 例題 3：[698. Partition to K Equal Sum Subsets](https://leetcode.com/problems/partition-to-k-equal-sum-subsets/)

能不能把陣列分成 `k` 個總和相等的子集合？每組的目標是 `total / k`。

依序把數放進「目前這一組」，裝滿就開下一組。`dp[mask]` = 用掉 `mask` 這些數之後，「目前這一組」已經裝了多少（`−1` 代表做不到）。因為之前的組都恰好裝滿，`dp[mask] = sum(mask) % target`，所以只需要記「能不能做到」。

```python
def can_partition_k_subsets(nums, k):
    total = sum(nums)
    if total % k:
        return False
    target = total // k
    if max(nums) > target:
        return False
    n = len(nums)
    reachable = [False] * (1 << n)
    reachable[0] = True
    subset_sum = [0] * (1 << n)
    for mask in range(1 << n):
        if not reachable[mask]:
            continue
        room = target - subset_sum[mask] % target     # 目前這一組還能裝多少
        for j in range(n):
            if not mask >> j & 1 and nums[j] <= room:
                new = mask | (1 << j)
                if not reachable[new]:
                    reachable[new] = True
                    subset_sum[new] = subset_sum[mask] + nums[j]
    return reachable[(1 << n) - 1]
```

「只能放進目前這一組、而且不能超過」的限制，保證了每組都恰好裝滿才開下一組。

## 3. 路徑：dp[mask][last]

當下一步的成本取決於**目前在哪裡**時，狀態要多一維：`dp[mask][i]` = 走過 `mask` 這些點、目前停在 `i`。

### 例題 4：旅行推銷員（TSP）

`n` 個城市，`dist[i][j]` 是距離。從城市 0 出發，每個城市恰好拜訪一次，最後回到 0，最短總距離是多少？

```python
def tsp(dist):
    n = len(dist)
    INF = float('inf')
    full = (1 << n) - 1
    dp = [[INF] * n for _ in range(1 << n)]
    dp[1][0] = 0                             # 只拜訪了城市 0，停在 0
    for mask in range(1 << n):
        for i in range(n):
            if dp[mask][i] == INF:
                continue
            for j in range(n):
                if not mask >> j & 1:
                    new = mask | (1 << j)
                    dp[new][j] = min(dp[new][j], dp[mask][i] + dist[i][j])
    return min(dp[full][i] + dist[i][0] for i in range(n)) if n > 1 else 0
```

時間 `O(2ⁿ × n²)`。[943. Find the Shortest Superstring](https://leetcode.com/problems/find-the-shortest-superstring/) 就是 TSP：城市是字串，距離是「接上去要多加幾個字元」。

### 例題 5：[847. Shortest Path Visiting All Nodes](https://leetcode.com/problems/shortest-path-visiting-all-nodes/)

無向連通圖，可以從任何節點出發、任何節點結束、重複經過節點和邊，求拜訪所有節點的最短路徑長度。

每條邊長度都是 1，而且可以重複走，所以用 **BFS** 在狀態 `(mask, 目前節點)` 上找最少步數；所有節點同時當起點（多源 BFS）。

```python
from collections import deque


def shortest_path_length(graph):
    n = len(graph)
    full = (1 << n) - 1
    if n == 1:
        return 0
    seen = {(1 << i, i) for i in range(n)}
    queue = deque((1 << i, i, 0) for i in range(n))
    while queue:
        mask, u, d = queue.popleft()
        for v in graph[u]:
            state = (mask | (1 << v), v)
            if state[0] == full:
                return d + 1
            if state not in seen:
                seen.add(state)
                queue.append((state[0], v, d + 1))
    return -1
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 指派問題 | O(n · 2ⁿ) | O(2ⁿ) |
| 子集合的可行性 | O(n · 2ⁿ) | O(2ⁿ) |
| 路徑（旅行推銷員） | O(n² · 2ⁿ) | O(n · 2ⁿ) |

## 5. 常見錯誤

1. **`n` 太大**：`2ⁿ × n²` 在 `n = 20` 時是 4 億，Python 會太慢；先估算再決定。
2. **位元運算優先順序**：Python 的 `mask >> j & 1` 是 `(mask >> j) & 1`，但 `mask & 1 << j == 0` 會被解讀成 `mask & ((1 << j) == 0)`，因此必須加上括號。
3. **路徑問題只用 `dp[mask]`**：下一步的成本取決於目前位置，必須記最後一個點。
4. **TSP 忘了回到起點**：最後要加上 `dist[i][0]`。
5. **698 沒有限制「只能放進目前這一組」**：會把數分散到多組，狀態意義就錯了。

## 練習

- [1879](https://leetcode.com/problems/minimum-xor-sum-of-two-arrays/)、[526](https://leetcode.com/problems/beautiful-arrangement/)、[698](https://leetcode.com/problems/partition-to-k-equal-sum-subsets/)、[847](https://leetcode.com/problems/shortest-path-visiting-all-nodes/)（本篇例題）
- [1125. Smallest Sufficient Team](https://leetcode.com/problems/smallest-sufficient-team/)：`dp[技能的 mask]` = 最少人數
- [943. Find the Shortest Superstring](https://leetcode.com/problems/find-the-shortest-superstring/)：TSP 並還原路徑
- [1986. Minimum Number of Work Sessions to Finish the Tasks](https://leetcode.com/problems/minimum-number-of-work-sessions-to-finish-the-tasks/)：和 698 同一個想法

下一篇：[10-8 樹形動態規劃](/articles/10/08_tree_dp)。
