---
title: 10-1. 一維動態規劃
order: 1
description: 線性 DP 的兩種狀態定義：前 i 個元素的最佳值，與以第 i 個元素結尾的最佳值；應用於打家劫舍、最大子陣列、解碼方法、單字拆分與最長遞增子序列
tags:
  - 動態規劃
  - 線性 DP
  - 打家劫舍
  - LIS
date: '2026-12-06'
draft: false
---

# 一維動態規劃

一維 DP 的狀態定義主要有兩種，**選定狀態定義後即可推導轉移式**：

| 狀態 | 意思 | 答案 | 例子 |
|---|---|---|---|
| `dp[i]` = 考慮**前 i 個**元素 | 第 i 個可選可不選 | `dp[n]` | 打家劫舍、解碼方法 |
| `dp[i]` = **以第 i 個結尾** | 第 i 個必須用 | `max(dp)` | 最大子陣列和、LIS |

「子陣列」（連續）通常用「以 i 結尾」；「子集合、選或不選」通常用「前 i 個」。

## 1. 前 i 個：選或不選

### 例題 1：[198. House Robber](https://leetcode.com/problems/house-robber/)

一排房子，`nums[i]` 是第 `i` 間的錢，不能偷相鄰的兩間，最多偷多少？

`dp[i]` = 考慮前 `i` 間房子能偷到的最多錢。第 `i` 間（索引 `i − 1`）只有兩種選擇：

- 不偷：`dp[i − 1]`。
- 偷：前一間不能偷，所以是 `dp[i − 2] + nums[i − 1]`。

<array-viz data-id="dp-house-robber"></array-viz>

```python
def rob(nums):
    prev2, prev1 = 0, 0                  # dp[i − 2], dp[i − 1]
    for x in nums:
        prev2, prev1 = prev1, max(prev1, prev2 + x)
    return prev1
```

C++ 版本：

```cpp
int rob(const vector<int>& nums) {
    int prev2 = 0, prev1 = 0;
    for (int x : nums) {
        int cur = max(prev1, prev2 + x);
        prev2 = prev1;
        prev1 = cur;
    }
    return prev1;
}
```

### 例題 2：[213. House Robber II](https://leetcode.com/problems/house-robber-ii/)

房子排成**一圈**，第一間和最後一間也相鄰。第一間和最後一間不能同時偷，所以分成兩種情況各做一次：不偷最後一間（`nums[:-1]`）、不偷第一間（`nums[1:]`），取較大的。

```python
def rob_circle(nums):
    if len(nums) == 1:
        return nums[0]
    return max(rob(nums[:-1]), rob(nums[1:]))
```

「環狀」轉成「兩次線性」是很常見的技巧。

### 例題 3：[91. Decode Ways](https://leetcode.com/problems/decode-ways/)

`'A' → "1"`、…、`'Z' → "26"`。給一串數字，有幾種解碼方式？

`dp[i]` = 前 `i` 個字元的解碼方式數。最後一步可能是：

- 最後 1 個字元自成一個字母：它不是 `'0'`，加上 `dp[i − 1]`。
- 最後 2 個字元合成一個字母：它們在 `"10"` 到 `"26"` 之間，加上 `dp[i − 2]`。

```python
def num_decodings(s):
    n = len(s)
    dp = [0] * (n + 1)
    dp[0] = 1                            # 空字串有一種解法：什麼都不做
    for i in range(1, n + 1):
        if s[i - 1] != '0':
            dp[i] += dp[i - 1]
        if i >= 2 and '10' <= s[i - 2:i] <= '26':
            dp[i] += dp[i - 2]
    return dp[n]
```

### 例題 4：[139. Word Break](https://leetcode.com/problems/word-break/)

字串 `s` 能不能切成字典裡的單字？`dp[i]` = 前 `i` 個字元能不能切好。最後一個單字是 `s[j:i]`，只要有任何一個 `j` 讓 `dp[j]` 為真、`s[j:i]` 在字典裡，`dp[i]` 就為真。

```python
def word_break(s, word_dict):
    words = set(word_dict)
    max_len = max(map(len, words), default=0)
    dp = [False] * (len(s) + 1)
    dp[0] = True
    for i in range(1, len(s) + 1):
        for j in range(max(0, i - max_len), i):     # 最後一個單字不會比最長的單字長
            if dp[j] and s[j:i] in words:
                dp[i] = True
                break
    return dp[-1]
```

## 2. 以 i 結尾：連續子陣列

### 例題 5：[53. Maximum Subarray](https://leetcode.com/problems/maximum-subarray/)

求連續子陣列的最大和。

`dp[i]` = **以 `nums[i]` 結尾**的最大子陣列和。以 `i` 結尾的子陣列，要嘛只有 `nums[i]` 自己，要嘛接在「以 `i − 1` 結尾的最佳子陣列」後面：`dp[i] = max(nums[i], dp[i − 1] + nums[i])`。前面的和是負的就不要接。答案是所有 `dp[i]` 的最大值。（這就是 Kadane 演算法。）

```python
def max_sub_array(nums):
    cur = best = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)            # 以 x 結尾的最大和
        best = max(best, cur)
    return best
```

### 例題 6：[152. Maximum Product Subarray](https://leetcode.com/problems/maximum-product-subarray/)

求連續子陣列的最大**乘積**。乘上一個負數，最大會變最小、最小會變最大，所以要同時記住「以 `i` 結尾的最大乘積」和「最小乘積」。

```python
def max_product(nums):
    hi = lo = best = nums[0]
    for x in nums[1:]:
        candidates = (x, hi * x, lo * x)
        hi, lo = max(candidates), min(candidates)
        best = max(best, hi)
    return best
```

## 3. 以 i 結尾：子序列

### 例題 7：[300. Longest Increasing Subsequence](https://leetcode.com/problems/longest-increasing-subsequence/)

最長**嚴格遞增子序列**（可以不連續）的長度。

`dp[i]` = 以 `nums[i]` 結尾的最長遞增子序列長度。它的前一個元素可以是任何 `j < i` 且 `nums[j] < nums[i]` 的位置：`dp[i] = 1 + max(dp[j])`。`O(n²)`。

```python
def length_of_lis(nums):
    dp = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp)
```

`O(n log n)` 的做法在 [10-11 動態規劃的最佳化方法](/articles/10/11_dp_optimization)。

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 打家劫舍、最大子陣列和、最大乘積 | O(n) | O(1) |
| 解碼方法 | O(n) | O(n)，可壓縮至 O(1) |
| 單字拆分（最長單字 L） | O(n · L²) | O(n) |
| 最長遞增子序列 | O(n²) | O(n) |

單字拆分的 L² 包含建立子字串的成本。

## 5. 常見錯誤

1. **「以 i 結尾」的答案寫成 `dp[n − 1]`**：最佳的子陣列不一定在最後結束，要取 `max(dp)`。
2. **計數 DP 的 `dp[0]` 寫成 0**：空字串、空集合通常算「一種方法」。
3. **最大乘積只記最大值**：負數會讓最小值翻身成最大值。
4. **環狀問題直接套線性**：要拆成兩種情況。
5. **解碼方法沒處理 `'0'`**：`"0"` 不能單獨解碼，`"30"` 也不行。

## 練習

- [70](https://leetcode.com/problems/climbing-stairs/)、[198](https://leetcode.com/problems/house-robber/)、[213](https://leetcode.com/problems/house-robber-ii/)、[91](https://leetcode.com/problems/decode-ways/)、[139](https://leetcode.com/problems/word-break/)、[53](https://leetcode.com/problems/maximum-subarray/)、[152](https://leetcode.com/problems/maximum-product-subarray/)、[300](https://leetcode.com/problems/longest-increasing-subsequence/)（本篇例題）
- [740. Delete and Earn](https://leetcode.com/problems/delete-and-earn/)：轉換之後就是打家劫舍
- [746. Min Cost Climbing Stairs](https://leetcode.com/problems/min-cost-climbing-stairs/)：爬樓梯的最小成本版
- 技巧課程：[線性 DP](/patterns/dp-linear)

下一篇：[10-2 區間動態規劃](/articles/10/02_interval_dp)。
