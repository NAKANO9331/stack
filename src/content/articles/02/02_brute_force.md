---
title: 02-2. 暴力法與對照測試
order: 2
description: 列舉子集合、排列與數對的方法及其成本；以暴力解作為最佳化的起點，並以隨機對照測試驗證正確性
tags:
  - 暴力法
  - 列舉
  - 對照測試
date: '2026-12-06'
draft: false
---

# 暴力法與對照測試

**暴力法**（brute force）列舉所有可能的答案並逐一檢查。它有三個用途：

1. **小規模輸入的正式解法**：`n ≤ 20` 時列舉子集合、`n ≤ 8` 時列舉排列皆可行。
2. **最佳化的起點**：由暴力解找出重複計算與可排除的情況，即為最佳化的方向。
3. **驗證工具**：以隨機的小規模輸入比對暴力解與最佳化後的解（**對照測試**），能有效找出邊界錯誤。

## 1. 列舉方式

| 列舉什麼 | 數量 | 寫法 |
|---|---|---|
| 所有數對 `(i, j)` | O(n²) | 兩層迴圈 |
| 所有子陣列 | O(n²) 個，加總要 O(n³)，用前綴和降到 O(n²) | 兩層迴圈 |
| 所有子集合 | O(2ⁿ) | 位元遮罩 `mask` 從 0 到 2ⁿ − 1 |
| 所有排列 | O(n!) | `itertools.permutations` 或回溯 |

```python
from itertools import combinations, permutations


def all_subsets(items):
    """用位元遮罩列舉子集合：mask 的第 i 位是 1 代表選了 items[i]。"""
    n = len(items)
    return [[items[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]


def all_pairs(items):
    return list(combinations(items, 2))


def all_orders(items):
    return list(permutations(items))
```

## 2. 例題：由暴力解逐步最佳化

### 例題 1：[53. Maximum Subarray](https://leetcode.com/problems/maximum-subarray/)

求連續子陣列的最大和。

**暴力（O(n³)）**：列舉每個子陣列，各自加總。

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

三個版本的結果必須一致，因此可以用最簡單的版本驗證最快的版本。

### 例題 2：[78. Subsets](https://leetcode.com/problems/subsets/)

列出所有子集合。這題的輸出本身就有 `2ⁿ` 個，所以列舉就是最佳解。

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

## 3. 降低列舉成本的方法

- **提前結束**：找到答案就停（但要確定之後不會有更好的）。
- **剪枝**：目前的部分解已經不可能比最佳解更好，就不要繼續（這就是[回溯](/articles/02/06_backtracking)與[分支定界](/articles/02/07_branch_and_bound)）。
- **預先計算**：前綴和、雜湊表，把內層迴圈的重複計算移除。
- **縮小列舉範圍**：例如列舉較短的那一邊、只列舉可能的值。

## 4. 對照測試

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

例如：`check_against_brute(max_subarray, max_subarray_brute, lambda: ([random.randint(-5, 5) for _ in range(random.randint(1, 8))],))`。輸入規模小，發現不一致時容易手動追蹤原因。

## 5. 常見錯誤

1. **沒有先估算就寫暴力**：`2³⁰` 或 `15!` 都太大了。
2. **列舉時漏掉邊界**：例如空子集合、長度為 1 的子陣列。
3. **暴力解本身就錯**：兩個版本同時出錯時無法偵測，因此暴力解應以可讀性優先。
4. **以為暴力必定逾時**：先看限制，`n` 小時暴力就是最好的解。

## 練習

- [53](https://leetcode.com/problems/maximum-subarray/)、[78](https://leetcode.com/problems/subsets/)、[1601](https://leetcode.com/problems/maximum-number-of-achievable-transfer-requests/)（本篇例題）
- [1. Two Sum](https://leetcode.com/problems/two-sum/)：先寫 O(n²)，再用雜湊表最佳化
- [1291. Sequential Digits](https://leetcode.com/problems/sequential-digits/)：可能的答案很少，全部列出來篩選

下一篇：[02-3 分治法](/articles/02/03_divide_and_conquer)。
