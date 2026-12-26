---
title: 02-2. 暴力法：先寫出正確的解
order: 2
description: 枚舉所有可能是最直接的解法；學會枚舉子集合、排列、數對，估算暴力的複雜度，並把暴力解當成優化的起點與驗證工具
tags:
  - 暴力法
  - 枚舉
  - 對拍
date: '2026-12-06'
draft: false
---

# 暴力法：先寫出正確的解

**暴力法**（brute force）就是把所有可能的答案都試一遍。它常被看成「笨方法」，但其實非常重要：

1. **規模小時，它就是正解**：`n ≤ 20` 枚舉子集合、`n ≤ 8` 枚舉排列，都很合理。
2. **它是優化的起點**：寫出暴力解，找出「重複算了什麼」「哪些情況不用看」，就是優化的方向。
3. **它是驗證工具**：拿暴力解和優化後的解在隨機小資料上比對（**對拍**），最能抓出邊界錯誤。這個網站所有文章的程式碼，都是這樣驗證的。

## 1. 常見的枚舉方式

| 枚舉什麼 | 數量 | 寫法 |
|---|---|---|
| 所有數對 `(i, j)` | O(n²) | 兩層迴圈 |
| 所有子陣列 | O(n²) 個，加總要 O(n³)，用前綴和降到 O(n²) | 兩層迴圈 |
| 所有子集合 | O(2ⁿ) | 位元遮罩 `mask` 從 0 到 2ⁿ − 1 |
| 所有排列 | O(n!) | `itertools.permutations` 或回溯 |

```python
from itertools import combinations, permutations


def all_subsets(items):
    """用位元遮罩枚舉子集合：mask 的第 i 位是 1 代表選了 items[i]。"""
    n = len(items)
    return [[items[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]


def all_pairs(items):
    return list(combinations(items, 2))


def all_orders(items):
    return list(permutations(items))
```

## 2. 例題：從暴力到優化

### 例題 1：[53. Maximum Subarray](https://leetcode.com/problems/maximum-subarray/)

求連續子陣列的最大和。

**暴力（O(n³)）**：枚舉每個子陣列，各自加總。

```python
def max_subarray_brute(nums):
    n = len(nums)
    return max(sum(nums[i:j]) for i in range(n) for j in range(i + 1, n + 1))
```

**觀察一**：固定左端 `i`，右端往右延伸時，總和只要加上新的一個數，不用重新加總 → O(n²)。

```python
def max_subarray_quadratic(nums):
    best = nums[0]
    for i in range(len(nums)):
        s = 0
        for j in range(i, len(nums)):
            s += nums[j]
            best = max(best, s)
    return best
```

**觀察二**：以 `j` 結尾的最大和，只取決於以 `j − 1` 結尾的最大和（前面是負的就不要接）→ O(n)，也就是 [Kadane 演算法](/articles/10/01_one_dimensional_dp)。

```python
def max_subarray(nums):
    cur = best = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best
```

三個版本的答案一定相同——這正是對拍的意義：用最簡單、最不會錯的版本，去檢查最快的版本。

### 例題 2：[78. Subsets](https://leetcode.com/problems/subsets/)

列出所有子集合。這題的輸出本身就有 `2ⁿ` 個，所以枚舉就是最佳解。

```python
def subsets(nums):
    return all_subsets(nums)
```

### 例題 3：[1601. Maximum Number of Achievable Transfer Requests](https://leetcode.com/problems/maximum-number-of-achievable-transfer-requests/)

`n` 棟大樓，`requests[i] = [from, to]` 是一個員工想搬家的請求。選一些請求同時完成，條件是每棟大樓**搬出和搬入的人數相同**。最多能完成幾個請求？請求數最多 16。

`16` 個請求、`2¹⁶ = 65536` 種選法，每種檢查 `O(請求數 + n)`，暴力完全可行。

```python
def maximum_requests(n, requests):
    best = 0
    m = len(requests)
    for mask in range(1 << m):
        balance = [0] * n
        count = 0
        for i in range(m):
            if mask >> i & 1:
                a, b = requests[i]
                balance[a] -= 1
                balance[b] += 1
                count += 1
        if count > best and all(x == 0 for x in balance):
            best = count
    return best
```

## 3. 讓暴力快一點的小技巧

- **提前結束**：找到答案就停（但要確定之後不會有更好的）。
- **剪枝**：目前的部分解已經不可能比最佳解更好，就不要繼續（這就是[回溯](/articles/02/06_backtracking)與[分支定界](/articles/02/07_branch_and_bound)）。
- **預先計算**：前綴和、雜湊表，把內層迴圈的重複計算拿掉。
- **縮小枚舉範圍**：例如枚舉較短的那一邊、只枚舉可能的值。

## 4. 對拍：用暴力驗證優化解

```python
import random


def check_against_brute(fast, brute, gen, trials=500):
    """用隨機資料比較兩個函式。gen() 回傳一組輸入（tuple）。回傳第一個不一致的輸入，全部一致就回傳 None。"""
    for _ in range(trials):
        args = gen()
        if fast(*args) != brute(*args):
            return args
    return None
```

例如：`check_against_brute(max_subarray, max_subarray_brute, lambda: ([random.randint(-5, 5) for _ in range(random.randint(1, 8))],))`。找到不一致的輸入時，它通常很小，很容易手動追蹤錯在哪裡。

## 5. 常見錯誤

1. **沒有先估算就寫暴力**：`2³⁰` 或 `15!` 都太大了。
2. **枚舉時漏掉邊界**：例如空子集合、長度為 1 的子陣列。
3. **暴力解本身就錯**：對拍時兩邊一起錯就抓不到，暴力解要寫得越直白越好。
4. **以為暴力一定逾時**：先看限制，`n` 小時暴力就是最好的解。

## 練習

- [53](https://leetcode.com/problems/maximum-subarray/)、[78](https://leetcode.com/problems/subsets/)、[1601](https://leetcode.com/problems/maximum-number-of-achievable-transfer-requests/)（本篇例題）
- [1. Two Sum](https://leetcode.com/problems/two-sum/)：先寫 O(n²)，再用雜湊表優化
- [1291. Sequential Digits](https://leetcode.com/problems/sequential-digits/)：可能的答案很少，全部列出來篩選

下一篇：[02-3 分治法](/articles/02/03_divide_and_conquer)。
