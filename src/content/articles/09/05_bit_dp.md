---
title: 09-5. SOS DP、指派計數與格雷碼
order: 5
description: 以 SOS DP 在 O(n · 2ⁿ) 內計算每個遮罩所有子集合的總和、以物品為階段的指派計數，以及相鄰僅差一個位元的格雷碼
tags:
  - 位元運算
  - 狀態壓縮
  - SOS DP
  - 格雷碼
date: '2026-12-06'
draft: false
---

# SOS DP、指派計數與格雷碼

用遮罩當 DP 狀態的基本題型（指派問題、旅行推銷員、訪問所有節點）在[狀態壓縮 DP](/articles/10/07_bitmask_dp)。本篇處理三個進階主題。

## 1. 子集合總和（SOS DP）

**問題**：每個遮罩 `m` 有一個值 `a[m]`，對每個 `m` 求 `F[m] = Σ a[s]`，其中 `s` 是 `m` 的所有子集合。

直接列舉子遮罩是 `O(3ⁿ)`（見 [09-2](/articles/09/02_advanced_bitwise)）。**SOS DP**（Sum over Subsets）把它降到 `O(n · 2ⁿ)`：**一個位元一個位元地處理**，第 `i` 輪讓 `F[m]` 加上「第 `i` 位從 1 變 0」的那個遮罩。

```python
def sum_over_subsets(a, n):
    """a 的長度是 2ⁿ。回傳 F：F[m] = 所有 s ⊆ m 的 a[s] 總和。"""
    F = list(a)
    for i in range(n):
        for m in range(1 << n):
            if m >> i & 1:
                F[m] += F[m ^ (1 << i)]
    return F
```

**正確性**：處理完前 `i` 個位元後，`F[m]` = 所有「前 `i` 位是 `m` 的子集合、其他位和 `m` 完全一樣」的 `s` 的總和。每處理一個新位元，就把「這一位是 0」的那一半加進來。處理完全部 `n` 位，就涵蓋了所有子集合。

C++ 版本：

```cpp
vector<long long> sumOverSubsets(vector<long long> F, int n) {
    for (int i = 0; i < n; i++)
        for (int m = 0; m < (1 << n); m++)
            if (m >> i & 1) F[m] += F[m ^ (1 << i)];
    return F;
}
```

### 例題 1：數「兩兩 AND 為 0」的數對

給一個陣列（值 < 2²⁰），有幾對 `(i, j)`（`i < j`）滿足 `a[i] & a[j] == 0`？

`a[i] & a[j] == 0` ⇔ `a[j]` 是 `~a[i]`（在 20 位內）的子集合。先數每個值出現幾次 `cnt[v]`，SOS 得到 `F[m]` = 是 `m` 的子集合的數有幾個。對每個 `a[i]`，加上 `F[full ^ a[i]]`；最後扣掉 `a[i]` 和自己配對的情況（只有 `a[i] == 0` 時會發生），再除以 2。

```python
def count_and_zero_pairs(nums, bits=20):
    full = (1 << bits) - 1
    cnt = [0] * (1 << bits)
    for v in nums:
        cnt[v] += 1
    F = sum_over_subsets(cnt, bits)
    total = sum(F[full ^ v] for v in nums)
    total -= cnt[0]                          # 0 & 0 == 0：每個 0 都和自己配到一次
    return total // 2
```

## 2. 以「物品」為階段的指派計數

### 例題 2：[1434. Number of Ways to Wear Different Hats to Each Other](https://leetcode.com/problems/number-of-ways-to-wear-different-hats-to-each-other/)

`n ≤ 10` 個人、40 種帽子，每個人有喜歡的帽子清單。每人戴一頂喜歡的、而且彼此不同的帽子，有幾種方式？（對 `10⁹ + 7` 取餘數。）

如果以人為狀態，「用過哪些帽子」要 2⁴⁰，太大。**反過來**：狀態是「**哪些人**已經戴好帽子」（2¹⁰），一頂一頂帽子考慮：這頂帽子不給任何人，或給一個喜歡它、還沒戴帽子的人。

```python
def number_ways(hats):
    MOD = 10**9 + 7
    n = len(hats)
    who_likes = [[] for _ in range(41)]
    for person, hs in enumerate(hats):
        for h in hs:
            who_likes[h].append(person)
    dp = [0] * (1 << n)
    dp[0] = 1
    for h in range(1, 41):
        new = dp[:]                          # 這頂帽子不給任何人
        for mask in range(1 << n):
            if dp[mask]:
                for p in who_likes[h]:
                    if not mask >> p & 1:
                        new[mask | (1 << p)] = (new[mask | (1 << p)] + dp[mask]) % MOD
        dp = new
    return dp[(1 << n) - 1]
```

**選擇狀態的原則：讓「用遮罩表示的那一邊」是比較小的那一邊**。

## 3. 格雷碼

### 例題 3：[89. Gray Code](https://leetcode.com/problems/gray-code/)

`n` 位元的格雷碼：`0 … 2ⁿ − 1` 的一種排列，**相鄰兩個（包含頭尾）只差一個位元**，從 0 開始。

公式：第 `i` 個格雷碼是 `i ^ (i >> 1)`。

```python
def gray_code(n):
    return [i ^ (i >> 1) for i in range(1 << n)]
```

**相鄰只差一位的原因**：`i` 加 1 時，最低的一段 `0111…1` 變成 `1000…0`。這段在 `i ^ (i >> 1)` 裡，只有最高的那個「交界位」改變，其他位的 XOR 結果都不變。另一種理解是**鏡像構造**：`n` 位的格雷碼 = `n − 1` 位的序列，接上「反轉後、最高位補 1」的同一個序列。

格雷碼的應用：旋轉編碼器（避免多個位元同時變化造成讀取錯誤）、用最少的變化走遍所有子集合。

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| SOS DP | O(n · 2ⁿ) | O(2ⁿ) |
| 指派計數（n 人、m 種物品） | O(m · n · 2ⁿ) | O(2ⁿ) |
| 格雷碼 | O(2ⁿ) | O(1)（不含輸出） |

## 5. 常見錯誤

1. **SOS DP 的迴圈順序對調**（外層遮罩、內層位元）：結果會錯。外層必定是位元。
2. **SOS 數對時沒有扣掉自己和自己配對**。
3. **1434 題以人為階段、帽子用遮罩**：2⁴⁰ 無法執行。
4. **格雷碼頭尾不相鄰**：用公式得到的序列，最後一個 `2^(n−1)` 和 0 只差一位，是循環的。

## 練習

- [1434](https://leetcode.com/problems/number-of-ways-to-wear-different-hats-to-each-other/)、[89](https://leetcode.com/problems/gray-code/)（本篇例題）
- [1178. Number of Valid Words for Each Puzzle](https://leetcode.com/problems/number-of-valid-words-for-each-puzzle/)：列舉子遮罩或 SOS
- [2172. Maximum AND Sum of Array](https://leetcode.com/problems/maximum-and-sum-of-array/)：以籃子為狀態的指派
- [421. Maximum XOR of Two Numbers in an Array](https://leetcode.com/problems/maximum-xor-of-two-numbers-in-an-array/)：二進位字典樹，見 [11-5](/articles/11/05_trie)

回到[本章總覽](/articles/09/00_introduction)。
