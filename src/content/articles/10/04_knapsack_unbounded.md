---
title: 10-4. 完全背包
order: 4
description: 每種物品可重複選取，一維更新方向與 0-1 背包相反；並以零錢兌換 II 與組合總和 IV 說明組合與排列的迴圈順序
tags:
  - 動態規劃
  - 背包問題
  - 完全背包
  - 零錢兌換
date: '2026-12-06'
draft: false
---

# 完全背包

和 [0-1 背包](/articles/10/03_knapsack_01) 唯一的差別：**每種物品可以拿任意多次**。

轉移變成：第 `i` 種物品不拿，或「拿了之後**還可以再拿**」：

```
dp[i][c] = max(dp[i − 1][c], dp[i][c − w] + v)        ← 注意是 dp[i]，不是 dp[i − 1]
```

壓成一維時，`dp[c − w]` 要用**這一輪已經更新過**的值，所以容量**從小到大**更新，與 0-1 背包相反。

```python
def unbounded_knapsack(weights, values, cap):
    dp = [0] * (cap + 1)
    for w, v in zip(weights, values):
        for c in range(w, cap + 1):          # 從小到大：dp[c − w] 可能已經包含這種物品
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[cap]
```

| | 0-1 背包 | 完全背包 |
|---|---|---|
| 每種物品 | 最多 1 個 | 任意多個 |
| 一維時容量的方向 | 大 → 小 | 小 → 大 |

## 1. 最少個數

### 例題 1：[322. Coin Change](https://leetcode.com/problems/coin-change/)

用最少的硬幣組成 `amount`，無法組成回傳 `-1`。硬幣可以重複用。

`dp[x]` = 組成 `x` 元最少要幾枚。`dp[0] = 0`，其他一開始是 ∞（無法組成）。

<array-viz data-id="dp-coin-change"></array-viz>

```python
def coin_change(coins, amount):
    INF = float('inf')
    dp = [0] + [INF] * amount
    for c in coins:
        for x in range(c, amount + 1):
            dp[x] = min(dp[x], dp[x - c] + 1)
    return -1 if dp[amount] == INF else dp[amount]
```

貪心（每次拿最大的）在這題是錯的：`coins = [1, 3, 4]`、`amount = 6`，貪心拿 4 + 1 + 1 共 3 枚，最佳是 3 + 3 共 2 枚。

C++ 版本：

```cpp
int coinChange(const vector<int>& coins, int amount) {
    const int INF = INT_MAX / 2;
    vector<int> dp(amount + 1, INF);
    dp[0] = 0;
    for (int c : coins)
        for (int x = c; x <= amount; x++)
            dp[x] = min(dp[x], dp[x - c] + 1);
    return dp[amount] >= INF ? -1 : dp[amount];
}
```

### 例題 2：[279. Perfect Squares](https://leetcode.com/problems/perfect-squares/)

最少用幾個完全平方數（1, 4, 9, …）加起來等於 `n`？就是硬幣面額為所有 ≤ `n` 的平方數的 322 題。

```python
def num_squares(n):
    squares = [k * k for k in range(1, int(n ** 0.5) + 2) if k * k <= n]
    return coin_change(squares, n)
```

## 2. 方法數：組合與排列

### 例題 3：[518. Coin Change II](https://leetcode.com/problems/coin-change-ii/)

組成 `amount` 有幾種**組合**（`1 + 2` 和 `2 + 1` 算同一種）？

```python
def change(amount, coins):
    dp = [1] + [0] * amount
    for c in coins:                          # 外層是硬幣
        for x in range(c, amount + 1):
            dp[x] += dp[x - c]
    return dp[amount]
```

### 例題 4：[377. Combination Sum IV](https://leetcode.com/problems/combination-sum-iv/)

雖然名字叫「組合」，但題目把**不同順序算成不同的方法**（`1 + 2` 和 `2 + 1` 是兩種），是**排列**。

```python
def combination_sum4(nums, target):
    dp = [1] + [0] * target
    for x in range(1, target + 1):           # 外層是金額
        for c in nums:
            if c <= x:
                dp[x] += dp[x - c]
    return dp[target]
```

**兩題只差迴圈順序，為什麼結果不同？**

- **硬幣在外層**：處理硬幣 `c` 時，`dp` 裡只包含「用前面幾種硬幣」的方法。所以每種組合只會以「硬幣種類由前到後」的固定順序被數到一次 → **組合**。
- **金額在外層**：`dp[x]` 考慮「最後一枚是哪一種」，每種硬幣都可以當最後一枚，不同順序會被分別數到 → **排列**。

| 迴圈順序 | 數的是 |
|---|---|
| 物品在外、容量在內 | 組合（不計順序） |
| 容量在外、物品在內 | 排列（計順序） |

## 3. 例題：可行性

### 例題 5：[139. Word Break](https://leetcode.com/problems/word-break/) 的背包觀點

[10-1](/articles/10/01_one_dimensional_dp) 的單字拆分，即為「物品（單字）可以重複用、**順序有意義**」的完全背包：容量是字串的前綴長度，外層跑容量。

```python
def word_break_knapsack(s, word_dict):
    dp = [True] + [False] * len(s)
    for i in range(1, len(s) + 1):           # 容量在外：順序有意義
        for w in word_dict:
            if len(w) <= i and dp[i - len(w)] and s[i - len(w):i] == w:
                dp[i] = True
                break
    return dp[-1]
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 零錢兌換、組合數、排列數 | O(n · amount) | O(amount) |
| 完全平方數 | O(n√n) | O(n) |

## 5. 常見錯誤

1. **完全背包容量由大到小更新**：每種物品只能拿一次，變成 0-1 背包。
2. **組合和排列的迴圈順序顛倒**：518 和 377 的答案會互換。
3. **最少個數的初始值設成 0**：所有 `dp[x]` 都會是 0。無法組成要設成 ∞。
4. **用 `float('inf') + 1` 比較**：在 Python 沒問題，但 C++ 的 `INT_MAX + 1` 會溢位，要留空間（`INT_MAX / 2`）。
5. **以貪心求最少硬幣數**：只有特定面額系統（例如 1、5、10、50）貪心才正確。

## 練習

- [322](https://leetcode.com/problems/coin-change/)、[279](https://leetcode.com/problems/perfect-squares/)、[518](https://leetcode.com/problems/coin-change-ii/)、[377](https://leetcode.com/problems/combination-sum-iv/)、[139](https://leetcode.com/problems/word-break/)（本篇例題）
- [983. Minimum Cost For Tickets](https://leetcode.com/problems/minimum-cost-for-tickets/)：每天的 DP，三種票是三種「物品」
- 技巧課程：[背包](/patterns/knapsack)

下一篇：[10-5 序列動態規劃](/articles/10/05_sequence_dp)。
