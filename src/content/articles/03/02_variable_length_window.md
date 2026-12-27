---
title: 03-2. 不定長滑動視窗
order: 2
description: 右端擴張、左端依條件收縮；區分求最長、求最短與求個數三種寫法，並說明其共同前提：單調性
tags:
  - 滑動視窗
  - 不定長視窗
  - 雙指標
date: '2026-12-06'
draft: false
---

# 不定長滑動視窗

適用於求「滿足特定條件的**連續**子陣列」之最長長度、最短長度或個數。步驟如下：

- `right` 每一步往右擴張一格，把新元素加入視窗。
- 視窗的狀態不符合要求時，`left` 往右收縮，直到符合為止。

`left` 和 `right` 都只會往右走，所以總共 `O(n)`。

## 1. 正確性前提：單調性

不定長視窗成立的前提：

> 如果視窗 `[left, right]` 不合法，那麼任何**包含它**的更大視窗也不合法。（等價地：合法視窗的任何子視窗也合法。）

例如「沒有重複字元」：一段有重複，再加長也必定有重複。所以當 `[left, right]` 不合法時，以 `left` 為起點、終點 ≥ `right` 的視窗皆可排除，因此 `left` 可以右移。這就是每一步「排除一批答案」的地方。

如果條件沒有單調性（例如陣列有負數時的「和 ≥ k」），這個方法會出錯，要改用[前綴和](/articles/11/01_prefix_sum)。

## 2. 求最長：不合法就收縮

<array-viz data-id="window-longest"></array-viz>

模板：

```
for right in range(n):
    把 nums[right] 加入視窗
    while 視窗不合法:
        把 nums[left] 移出視窗
        left += 1
    此時 [left, right] 合法 → 用 right - left + 1 更新最長
```

### 例題 1：[3. Longest Substring Without Repeating Characters](https://leetcode.com/problems/longest-substring-without-repeating-characters/)

最長的不含重複字元的子字串長度。

```python
def length_of_longest_substring(s):
    count = {}
    left = best = 0
    for right, ch in enumerate(s):
        count[ch] = count.get(ch, 0) + 1
        while count[ch] > 1:                 # 不合法：ch 重複了
            count[s[left]] -= 1
            left += 1
        best = max(best, right - left + 1)
    return best
```

小最佳化：記住每個字元**上一次出現的位置**，`left` 可以直接跳過去，不用逐格走（演示用的就是這個寫法）。兩種都是 `O(n)`。

C++ 版本：

```cpp
int lengthOfLongestSubstring(const string& s) {
    vector<int> count(256, 0);
    int left = 0, best = 0;
    for (int right = 0; right < (int)s.size(); right++) {
        unsigned char ch = s[right];
        count[ch]++;
        while (count[ch] > 1) count[(unsigned char)s[left++]]--;
        best = max(best, right - left + 1);
    }
    return best;
}
```

### 例題 2：[904. Fruit Into Baskets](https://leetcode.com/problems/fruit-into-baskets/)

一排果樹，`fruits[i]` 是種類。共有兩個籃子，每個籃子只能裝一種水果，從某棵樹開始往右連續摘，最多能摘幾棵？亦即：**最多包含 2 種數字的最長子陣列**。

```python
def total_fruit(fruits):
    count = {}
    left = best = 0
    for right, f in enumerate(fruits):
        count[f] = count.get(f, 0) + 1
        while len(count) > 2:
            g = fruits[left]
            count[g] -= 1
            if count[g] == 0:
                del count[g]                 # 種類數要正確，計數為 0 就刪掉
            left += 1
        best = max(best, right - left + 1)
    return best
```

### 例題 3：[1004. Max Consecutive Ones III](https://leetcode.com/problems/max-consecutive-ones-iii/)

二進位陣列，最多可以把 `k` 個 `0` 翻成 `1`，求最長的連續 `1`。等價於：**最多包含 `k` 個 0 的最長子陣列**。

```python
def longest_ones(nums, k):
    zeros = left = best = 0
    for right, x in enumerate(nums):
        zeros += x == 0
        while zeros > k:
            zeros -= nums[left] == 0
            left += 1
        best = max(best, right - left + 1)
    return best
```

## 3. 求最短：合法就收縮

求最短時方向相反：**視窗一合法，就盡量收縮 `left`**，每收縮一次都是一個更短的候選答案。

<array-viz data-id="window-shortest"></array-viz>

```
for right in range(n):
    把 nums[right] 加入視窗
    while 視窗合法:
        用 right - left + 1 更新最短
        把 nums[left] 移出視窗
        left += 1
```

### 例題 4：[209. Minimum Size Subarray Sum](https://leetcode.com/problems/minimum-size-subarray-sum/)

正整數陣列，找總和 ≥ `target` 的最短連續子陣列長度，沒有就回傳 0。（「正整數」保證了單調性。）

```python
def min_sub_array_len(target, nums):
    left = s = 0
    best = float('inf')
    for right, x in enumerate(nums):
        s += x
        while s >= target:
            best = min(best, right - left + 1)
            s -= nums[left]
            left += 1
    return 0 if best == float('inf') else best
```

### 例題 5：[76. Minimum Window Substring](https://leetcode.com/problems/minimum-window-substring/)

在 `s` 中找**最短**的子字串，包含 `t` 的所有字元（含重複次數）。和 438 一樣，用 `missing` 記錄「還差幾個字元」來判斷合法，避免每次比較整個計數。

```python
from collections import Counter


def min_window(s, t):
    need = Counter(t)
    missing = len(t)                         # 還差幾個字元（含重複）
    left = 0
    best = (float('inf'), 0, 0)
    for right, ch in enumerate(s):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1                        # 可以變成負數：代表多出來的
        while missing == 0:                  # 合法：包含 t 的所有字元
            if right - left + 1 < best[0]:
                best = (right - left + 1, left, right + 1)
            need[s[left]] += 1
            if need[s[left]] > 0:
                missing += 1                 # 移出的是必要字元，又不合法了
            left += 1
    return '' if best[0] == float('inf') else s[best[1]:best[2]]
```

## 4. 求個數：以 right 結尾的合法視窗數

### 例題 6：[713. Subarray Product Less Than K](https://leetcode.com/problems/subarray-product-less-than-k/)

正整數陣列，求乘積嚴格小於 `k` 的連續子陣列**個數**。

收縮到合法之後，`[left, right]` 合法，所以它的每個「以 `right` 結尾」的子陣列 `[left..right]`、`[left+1..right]`、…、`[right..right]` 也都合法，一共 `right − left + 1` 個。把它們加總，每個子陣列恰好被算一次（按結尾分類）。

```python
def num_subarray_product_less_than_k(nums, k):
    if k <= 1:
        return 0                             # 正整數的乘積至少是 1，不可能 < 1
    prod = 1
    left = count = 0
    for right, x in enumerate(nums):
        prod *= x
        while prod >= k:
            prod //= nums[left]
            left += 1
        count += right - left + 1
    return count
```

另一個常用技巧：「**恰好** `k` 個」= 「**最多** `k` 個」− 「**最多** `k − 1` 個」。例如 [992. Subarrays with K Different Integers](https://leetcode.com/problems/subarrays-with-k-different-integers/)：

```python
def subarrays_with_k_distinct(nums, k):
    def at_most(m):
        count = {}
        left = total = 0
        for right, x in enumerate(nums):
            count[x] = count.get(x, 0) + 1
            while len(count) > m:
                y = nums[left]
                count[y] -= 1
                if count[y] == 0:
                    del count[y]
                left += 1
            total += right - left + 1
        return total
    return at_most(k) - at_most(k - 1)
```

## 5. 三種寫法對照

| 求什麼 | `while` 的條件 | 什麼時候更新答案 |
|---|---|---|
| 最長 | 視窗**不合法** | `while` 之後（此時合法） |
| 最短 | 視窗**合法** | `while` 裡面（每縮一次都更新） |
| 個數 | 視窗**不合法** | `while` 之後，加上 `right − left + 1` |

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 求最長、最短、個數 | O(n) | O(1) 或 O(字元種類數) |

左右指標各自最多移動 n 次，因此總時間為 O(n)，而非 O(n²)。

## 7. 常見錯誤

1. **最長、最短的 `while` 條件寫反**：最長是「不合法就縮」，最短是「合法就縮」。
2. **計數歸零後沒刪掉鍵**：用 `len(count)` 算種類數時會多算。
3. **有負數還用滑動視窗**：單調性不成立，答案錯誤。
4. **乘積題沒有處理 `k ≤ 1`**：`while` 會把 `left` 推過 `right`。
5. **「恰好 k 個」直接用一個視窗做**：沒有單調性，要拆成兩個「最多」相減。

## 練習

- [3](https://leetcode.com/problems/longest-substring-without-repeating-characters/)、[904](https://leetcode.com/problems/fruit-into-baskets/)、[1004](https://leetcode.com/problems/max-consecutive-ones-iii/)、[209](https://leetcode.com/problems/minimum-size-subarray-sum/)、[76](https://leetcode.com/problems/minimum-window-substring/)、[713](https://leetcode.com/problems/subarray-product-less-than-k/)、[992](https://leetcode.com/problems/subarrays-with-k-different-integers/)（本篇例題）
- [424. Longest Repeating Character Replacement](https://leetcode.com/problems/longest-repeating-character-replacement/)：視窗長度 − 最多的字元數 ≤ k
- [1658. Minimum Operations to Reduce X to Zero](https://leetcode.com/problems/minimum-operations-to-reduce-x-to-zero/)：和 1423 一樣，反過來看中間剩下的
- 技巧課程：[最長視窗](/patterns/longest-window)、[最短視窗](/patterns/shortest-window)、[計數視窗](/patterns/count-window)

下一篇：[03-3 相向雙指標](/articles/03/03_opposite_two_pointers)。
