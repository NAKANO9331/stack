---
title: 02-5. 貪心法入門：每一步選目前最好的
order: 5
description: 貪心法快又簡單，但只有在「局部最佳能推出全域最佳」時才正確；用找零、區間排程、跳躍遊戲看懂貪心的證明方法（交換論證），以及什麼時候要改用 DP
tags:
  - 貪心法
  - 交換論證
  - 入門
date: '2026-12-06'
draft: false
---

# 貪心法入門：每一步選目前最好的

**貪心法**：每一步都做「**目前看起來最好**」的選擇，而且**不回頭**。它通常又快又好寫，但最大的問題是——**不一定正確**。

這一篇講貪心的基本觀念和證明方法；更多貪心題型在[第 13 章](/articles/13/00_introduction)。

## 1. 貪心什麼時候會錯

### 找零：貪心不一定對

用最少的硬幣湊出金額。貪心：每次拿**不超過剩餘金額的最大硬幣**。

```python
def greedy_coins(coins, amount):
    count = 0
    for c in sorted(coins, reverse=True):
        count += amount // c
        amount %= c
    return count if amount == 0 else -1
```

- 面額 `[1, 5, 10, 50]`、湊 `68`：貪心拿 50 + 10 + 5 + 1 + 1 + 1 = 6 枚，正確。
- 面額 `[1, 3, 4]`、湊 `6`：貪心拿 4 + 1 + 1 = 3 枚，但 3 + 3 = 2 枚才是最佳。

一般面額要用 [DP](/articles/10/04_knapsack_unbounded)。這個例子說明：**貪心必須證明**，不能憑感覺。

## 2. 區間排程：一個正確的貪心

### 例題 1：[435. Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/)

最少移除幾個區間，讓剩下的互不重疊？等價於：**最多能留下幾個互不重疊的區間**。

貪心：**依結束時間排序，每次選結束最早、而且不和已選的衝突的區間**。

```python
def erase_overlap_intervals(intervals):
    kept, end = 0, float('-inf')
    for s, e in sorted(intervals, key=lambda x: x[1]):
        if s >= end:                         # 不和上一個選的重疊（端點相接可以）
            kept += 1
            end = e
    return len(intervals) - kept
```

**為什麼對？交換論證**：

假設某個最佳解第一個選的區間是 `B`，而貪心選的是結束最早的 `A`（`A` 的結束 ≤ `B` 的結束）。把最佳解裡的 `B` 換成 `A`：`A` 結束得更早，所以不會和最佳解後面的區間衝突，換完之後仍然是合法的解，數量不變。對後面的每一步重複這個論證，就證明了貪心的結果和最佳解一樣好。

這是證明貪心最常用的方法：**證明「把最佳解的第一步換成貪心的選擇」不會變差**。

C++ 版本：

```cpp
int eraseOverlapIntervals(vector<vector<int>> intervals) {
    sort(intervals.begin(), intervals.end(), [](const auto& a, const auto& b) { return a[1] < b[1]; });
    int kept = 0;
    long long end = LLONG_MIN;
    for (auto& it : intervals)
        if (it[0] >= end) { kept++; end = it[1]; }
    return intervals.size() - kept;
}
```

（如果依**開始**時間排序、每次選開始最早的，就會出錯：一個開始很早但很長的區間會擋掉很多短區間。）

## 3. 例題：維護「能到達的最遠位置」

### 例題 2：[55. Jump Game](https://leetcode.com/problems/jump-game/)

`nums[i]` 是在位置 `i` 最多能往前跳幾步，能不能從 0 跳到最後？

維護「目前能到達的最遠位置」`reach`。掃到位置 `i` 時，如果 `i > reach`，代表走不到 `i`；否則用 `i + nums[i]` 更新 `reach`。

```python
def can_jump(nums):
    reach = 0
    for i, x in enumerate(nums):
        if i > reach:
            return False
        reach = max(reach, i + x)
    return True
```

### 例題 3：[45. Jump Game II](https://leetcode.com/problems/jump-game-ii/)

最少跳幾次到最後（保證能到）？像 BFS 一樣**一層一層**看：第 `k` 跳能到的位置是一段連續區間，下一跳能到的最遠位置是這段區間裡 `i + nums[i]` 的最大值。

```python
def jump(nums):
    jumps, cur_end, farthest = 0, 0, 0
    for i in range(len(nums) - 1):
        farthest = max(farthest, i + nums[i])
        if i == cur_end:                     # 這一跳能到的範圍走完了，必須再跳一次
            jumps += 1
            cur_end = farthest
    return jumps
```

## 4. 貪心 vs DP

| | 貪心 | DP |
|---|---|---|
| 每一步 | 只選一個（目前最好的） | 考慮所有選擇 |
| 回頭 | 不會 | 會（比較所有子問題） |
| 速度 | 通常 O(n) 或 O(n log n) | 通常較慢 |
| 正確性 | **需要證明** | 只要轉移正確就對 |

實戰建議：想到貪心時，先用**小的反例**測一測；找不到反例、又能說出交換論證，再放心用。不確定時，寫一個暴力或 DP 對拍。

## 5. 常見錯誤

1. **憑直覺用貪心，沒有驗證**：找零就是反例。
2. **排序的依據選錯**：區間排程要依結束時間，不是開始時間或長度。
3. **端點相接算不算重疊**：依題意決定 `>` 或 `>=`。
4. **跳躍遊戲 II 的迴圈跑到最後一格**：到了最後一格就不用再跳了，迴圈只到 `n − 2`。

## 練習

- [435](https://leetcode.com/problems/non-overlapping-intervals/)、[55](https://leetcode.com/problems/jump-game/)、[45](https://leetcode.com/problems/jump-game-ii/)（本篇例題）
- [455. Assign Cookies](https://leetcode.com/problems/assign-cookies/)：排序後雙指標配對
- [452. Minimum Number of Arrows to Burst Balloons](https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/)：和 435 同一個想法
- 技巧課程：[區間貪心](/patterns/greedy-interval)、[可到達範圍](/patterns/greedy-reach)

下一篇：[02-6 回溯法](/articles/02/06_backtracking)。
