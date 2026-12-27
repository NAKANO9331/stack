---
title: 10-9. 狀態機動態規劃
order: 9
description: 將每一步限制在有限個狀態，依轉移規則計算最佳值；以同一框架求解六種買賣股票問題
tags:
  - 動態規劃
  - 狀態機 DP
  - 買賣股票
date: '2026-12-06'
draft: false
---

# 狀態機動態規劃

有些問題每一步都處在**有限幾種狀態**之一，狀態之間按規則轉換。DP 的狀態就是 `dp[i][狀態]`：第 `i` 步結束時處在這個狀態的最佳值。畫出**狀態轉移圖**，轉移式就直接寫出來了。

買賣股票系列是最經典的例子。基本規則：一次最多持有一股，必須先買再賣。

## 1. 基本框架：持有 / 空手

每天結束時只有兩種狀態：

```
         買入（− 價格）
  空手 ───────────────▶ 持有
   ▲  ◀───────────────   │
   │     賣出（+ 價格）    │
   └─ 什麼都不做         └─ 什麼都不做
```

- `hold` = 今天結束時**持有**股票的最大利潤（買入時付出的錢算負的）。
- `free` = 今天結束時**空手**的最大利潤。

```
hold = max(hold, free − price)      # 繼續持有，或今天買入
free = max(free, hold + price)      # 繼續空手，或今天賣出
```

### 例題 1：[122. Best Time to Buy and Sell Stock II](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-ii/)

可以交易任意多次。直接套框架：

```python
def max_profit_unlimited(prices):
    hold, free = float('-inf'), 0
    for p in prices:
        hold, free = max(hold, free - p), max(free, hold + p)
    return free
```

（同時賦值確保兩個式子都用「昨天」的值。這題用 `free` 的新值算 `hold` 也不會錯——同一天買了又賣等於沒交易。）

### 例題 2：[121. Best Time to Buy and Sell Stock](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/)

**只能交易一次**。買入時，之前必定沒有利潤（還沒交易過），所以 `hold = max(hold, 0 − price)`。

```python
def max_profit_once(prices):
    hold, free = float('-inf'), 0
    for p in prices:
        hold, free = max(hold, -p), max(free, hold + p)
    return free
```

（等價於「到目前為止的最低價格」，用最低價買、今天賣。）

## 2. 限制交易次數

### 例題 3：[188. Best Time to Buy and Sell Stock IV](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iv/)

最多交易 `k` 次。狀態多一維「已經買了幾次」：`hold[j]` = 第 `j` 次買入後持有，`free[j]` = 完成 `j` 次交易後空手。

```python
def max_profit_k(k, prices):
    NEG = float('-inf')
    hold = [NEG] * (k + 1)                   # hold[j]：已經進行第 j 次買入，目前持有
    free = [0] + [NEG] * k                   # free[j]：已經完成 j 次交易，目前空手
    for p in prices:
        for j in range(1, k + 1):
            hold[j] = max(hold[j], free[j - 1] - p)
            free[j] = max(free[j], hold[j] + p)
    return max(free)
```

`k` 很大（≥ 天數的一半）時，限制等於沒有，直接用 122 題的解。

### 例題 4：[123. Best Time to Buy and Sell Stock III](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iii/)

最多兩次，就是 `k = 2`：

```python
def max_profit_twice(prices):
    return max_profit_k(2, prices)
```

C++ 版本（`k` 次）：

```cpp
int maxProfitK(int k, const vector<int>& prices) {
    const int NEG = INT_MIN / 2;
    vector<int> hold(k + 1, NEG), freeCash(k + 1, NEG);
    freeCash[0] = 0;
    for (int p : prices)
        for (int j = 1; j <= k; j++) {
            hold[j] = max(hold[j], freeCash[j - 1] - p);
            freeCash[j] = max(freeCash[j], hold[j] + p);
        }
    return *max_element(freeCash.begin(), freeCash.end());
}
```

## 3. 增加狀態

### 例題 5：[309. Best Time to Buy and Sell Stock with Cooldown](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-cooldown/)

賣出後的**隔天不能買**（冷卻一天）。空手分成兩種：「今天剛賣出」（明天不能買）和「可以買」。

```
  可以買 ──買──▶ 持有 ──賣──▶ 剛賣出
    ▲  ◀───────────────────────┘ （隔天自動變成可以買）
```

<array-viz data-id="dp-stock-cooldown"></array-viz>

```python
def max_profit_cooldown(prices):
    hold, sold, rest = float('-inf'), float('-inf'), 0
    for p in prices:
        hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
    return max(sold, rest)
```

### 例題 6：[714. Best Time to Buy and Sell Stock with Transaction Fee](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-transaction-fee/)

每次交易要付手續費 `fee`。在賣出（或買入）時扣掉即可。

```python
def max_profit_fee(prices, fee):
    hold, free = float('-inf'), 0
    for p in prices:
        hold, free = max(hold, free - p), max(free, hold + p - fee)
    return free
```

## 4. 狀態機的設計步驟

1. 列出每一步結束時**可能處在的狀態**，它們要能完整描述「之後能做什麼」。
2. 畫出狀態之間的轉換，以及每個轉換的收益。
3. 每個狀態的新值 = 所有「能轉進來」的舊狀態加上收益的最大值。
4. 初始值：不可能的狀態設成 −∞。

除了股票，像「字串裡的模式匹配」、「每天選做哪件事但有連續限制」也都是狀態機 DP。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 固定數量的狀態 | O(n) | O(1) |
| 最多 k 次交易 | O(nk) | O(k) |

## 6. 常見錯誤

1. **用今天剛更新的值算另一個狀態**：大部分情況要用昨天的值，同時賦值最安全。
2. **初始持有狀態設成 0**：還沒買就「持有」是不可能的，要設成 −∞（或 `−prices[0]`）。
3. **只能交易一次的題目，買入時用了 `free`**：`free` 可能已經包含之前的交易。
4. **冷卻期的答案只看 `rest`**：最後一天剛賣出也是合法的結束狀態。
5. **`k` 很大時建 `k` 個狀態**：會逾時或超記憶體，應先判斷是否等同於不限次數。

## 練習

- [121](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/)、[122](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-ii/)、[123](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iii/)、[188](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iv/)、[309](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-cooldown/)、[714](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-transaction-fee/)（本篇例題）
- [2786. Visit Array Positions to Maximize Score](https://leetcode.com/problems/visit-array-positions-to-maximize-score/)：狀態是最後一個數的奇偶

下一篇：[10-10 單調佇列與前綴和最佳化](/articles/10/10_dp_with_sliding_window)。
