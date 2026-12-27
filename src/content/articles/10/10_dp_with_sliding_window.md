---
title: 10-10. 單調佇列與前綴和最佳化
order: 10
description: 轉移需要範圍最大值或範圍總和時，以單調佇列或前綴和將單次轉移由 O(k) 降為 O(1)
tags:
  - 動態規劃
  - 單調佇列
  - 前綴和
  - 滑動視窗
date: '2026-12-06'
draft: false
---

# 單調佇列與前綴和最佳化

考慮以下形式的轉移：

```
dp[i] = nums[i] + max(dp[j])   其中 i − k ≤ j < i
```

直接計算時，每次轉移需要檢查 `k` 個值，總時間為 `O(n × k)`。但這個「最大值的範圍」是一個**長度 `k` 的滑動視窗**——用[單調佇列](/articles/03/01_fixed_length_window)維護視窗最大值，每次 `O(1)`，總共 `O(n)`。

同理，如果轉移是「前面一段範圍的**總和**」或「**有沒有**某個為真」，就用前綴和。

## 1. 範圍最大值：單調佇列

### 例題 1：[1696. Jump Game VI](https://leetcode.com/problems/jump-game-vi/)

從索引 0 出發，每次可以往前跳 1 到 `k` 步，分數是經過的所有 `nums` 的總和，求到達最後一個位置的最大分數。

`dp[i] = nums[i] + max(dp[i − k … i − 1])`。佇列存索引，對應的 `dp` 值由大到小。

```python
from collections import deque


def max_result(nums, k):
    n = len(nums)
    dp = [0] * n
    dp[0] = nums[0]
    dq = deque([0])                          # 存索引，dp 值由大到小
    for i in range(1, n):
        if dq[0] < i - k:
            dq.popleft()                     # 超出可跳範圍
        dp[i] = nums[i] + dp[dq[0]]
        while dq and dp[dq[-1]] <= dp[i]:
            dq.pop()                         # 比 dp[i] 差、又比它早過期，不會再被用到
        dq.append(i)
    return dp[-1]
```

C++ 版本：

```cpp
int maxResult(const vector<int>& nums, int k) {
    int n = nums.size();
    vector<long long> dp(n);
    deque<int> dq;
    dp[0] = nums[0];
    dq.push_back(0);
    for (int i = 1; i < n; i++) {
        if (dq.front() < i - k) dq.pop_front();
        dp[i] = nums[i] + dp[dq.front()];
        while (!dq.empty() && dp[dq.back()] <= dp[i]) dq.pop_back();
        dq.push_back(i);
    }
    return (int)dp[n - 1];
}
```

### 例題 2：[1425. Constrained Subsequence Sum](https://leetcode.com/problems/constrained-subsequence-sum/)

選一個非空子序列，相鄰兩個被選的元素索引差不超過 `k`，求最大總和。

`dp[i]` = 以 `nums[i]` 結尾的最大和 = `nums[i] + max(0, max(dp[i − k … i − 1]))`——前面的值是負的就不接，自己重新開始。

```python
def constrained_subset_sum(nums, k):
    dp = [0] * len(nums)
    dq = deque()
    for i, x in enumerate(nums):
        if dq and dq[0] < i - k:
            dq.popleft()
        dp[i] = x + max(0, dp[dq[0]] if dq else 0)
        while dq and dp[dq[-1]] <= dp[i]:
            dq.pop()
        dq.append(i)
    return max(dp)
```

## 2. 範圍存在性：前綴和

### 例題 3：[1871. Jump Game VII](https://leetcode.com/problems/jump-game-vii/)

二進位字串 `s`，從索引 0 出發（`s[0] == '0'`），每次可以從 `i` 跳到 `j`，其中 `i + min_jump ≤ j ≤ i + max_jump` 而且 `s[j] == '0'`。能不能到達最後一個位置？

`reach[j]` 為真，當且僅當 `s[j] == '0'`，而且範圍 `[j − max_jump, j − min_jump]` 裡**至少有一個**可到達的位置。「範圍內有幾個為真」用前綴和查。

```python
def can_reach(s, min_jump, max_jump):
    n = len(s)
    reach = [False] * n
    reach[0] = True
    prefix = [0] * (n + 1)                   # prefix[i] = reach[0 .. i − 1] 中為真的個數
    prefix[1] = 1
    for j in range(1, n):
        lo, hi = j - max_jump, j - min_jump
        if s[j] == '0' and hi >= 0:
            lo = max(lo, 0)
            reach[j] = prefix[hi + 1] - prefix[lo] > 0
        prefix[j + 1] = prefix[j] + reach[j]
    return reach[-1]
```

## 3. 題型辨識

- 轉移式裡出現「`max`／`min` over **一段連續範圍**的前一個狀態」，而且範圍隨 `i` 單調往右移 → 單調佇列。
- 轉移是「範圍內的**總和**或**計數**」→ 前綴和（必要時配合取餘數）。
- 範圍不是連續的、或不是單調移動 → 可能要用線段樹、平衡樹等更一般的結構（見[進階資料結構章](/articles/11/06_fenwick_tree_and_segment_tree)）。

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 單調佇列 | O(n) | O(n) |
| 前綴和 | O(n) | O(n) |

## 5. 常見錯誤

1. **先放入再檢查過期**：要先移除過期的、再取最大值計算 `dp[i]`，最後才把 `i` 放入。
2. **佇列存值不存索引**：無法判斷是否過期。
3. **1425 題沒有「重新開始」的選項**：前面的 `dp` 全為負時，應該只取自己。
4. **前綴和的索引差一**：`prefix[i]` 代表前 `i` 個（不含 `i`），範圍 `[lo, hi]` 的和是 `prefix[hi + 1] − prefix[lo]`。
5. **範圍左端小於 0 沒有截斷**。

## 練習

- [1696](https://leetcode.com/problems/jump-game-vi/)、[1425](https://leetcode.com/problems/constrained-subsequence-sum/)、[1871](https://leetcode.com/problems/jump-game-vii/)（本篇例題）
- [239. Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/)：單調佇列本身
- [45. Jump Game II](https://leetcode.com/problems/jump-game-ii/)：也可以用貪心在 O(n) 做到
- 技巧課程：[單調佇列](/patterns/monotone-queue)

下一篇：[10-11 動態規劃的最佳化方法](/articles/10/11_dp_optimization)。
