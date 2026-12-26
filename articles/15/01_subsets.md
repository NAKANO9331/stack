---
title: 15-1. 子集枚舉：同一題的七種寫法
order: 1
description: 以 LeetCode 78 為例比較子集枚舉的七種方法：回溯（起點索引）、選或不選、位元遮罩、逐步擴增、Gray code、顯式堆疊、分治；說明各自的順序、複雜度與適用場合，以及有重複元素、限制大小、只需要統計值時怎麼改
tags:
  - 回溯
  - 位元運算
  - 子集
  - 枚舉
date: '2026-12-07'
draft: false
---

# 子集枚舉：同一題的七種寫法

[78. Subsets](https://leetcode.com/problems/subsets/)：給一個元素互不相同的陣列，回傳所有子集（冪集）。

長度 n 的陣列有 **2ⁿ** 個子集，每個子集平均長 n/2，所以**輸出本身就是 Θ(n·2ⁿ)**。下面每一種方法都達到這個界限，差別在於**產生的順序**、**能不能剪枝**、**記憶體用量**與**容易延伸到哪些變形**。

| 方法 | 順序 | 能剪枝 | 額外空間 | 最適合 |
| --- | --- | --- | --- | --- |
| 1. 回溯（起點索引） | 字典序（按索引） | 能 | O(n) 遞迴 | 面試首選、各種變形 |
| 2. 選或不選 | 二元樹的葉子 | 能 | O(n) 遞迴 | 0/1 決策類問題 |
| 3. 位元遮罩 | 遮罩 0..2ⁿ−1 | 不方便 | O(1) | n ≤ 20、狀態壓縮 |
| 4. 逐步擴增 | 按加入順序 | 不能 | 結果本身 | 最短的寫法 |
| 5. Gray code | 相鄰只差一個 | 不能 | O(1) | 增量更新統計值 |
| 6. 顯式堆疊 | 同方法 1 | 能 | O(n) 堆疊 | 避免遞迴深度限制 |
| 7. 分治 | 左半 × 右半 | 部分 | 結果本身 | 折半搜尋（meet in the middle） |

## 1. 回溯：起點索引

每個遞迴節點**本身就是一個子集**（記錄下來），然後嘗試從 `start` 之後選下一個元素。每個子集只會以「索引遞增」的方式產生一次，不會重複。

```python
def subsets_backtrack(nums):
    res, path = [], []

    def dfs(start):
        res.append(path[:])               # 每個節點都是答案
        for i in range(start, len(nums)):
            path.append(nums[i])
            dfs(i + 1)
            path.pop()
    dfs(0)
    return res
```

```cpp
void dfs(const vector<int> &nums, int start, vector<int> &path, vector<vector<int>> &res) {
    res.push_back(path);
    for (int i = start; i < (int)nums.size(); i++) {
        path.push_back(nums[i]);
        dfs(nums, i + 1, path, res);
        path.pop_back();
    }
}

vector<vector<int>> subsets(vector<int> &nums) {
    vector<vector<int>> res;
    vector<int> path;
    dfs(nums, 0, path, res);
    return res;
}
```

`nums = [1, 2, 3]` 的順序：`[] [1] [1,2] [1,2,3] [1,3] [2] [2,3] [3]`。這是最通用的模板，見[回溯](/articles/02/06_backtracking)。

## 2. 選或不選

對每個元素做一個二元決定，遞迴樹有 2ⁿ 個葉子，每個葉子是一個子集。

```python
def subsets_binary(nums):
    res, path = [], []

    def dfs(i):
        if i == len(nums):
            res.append(path[:])
            return
        dfs(i + 1)                        # 不選 nums[i]
        path.append(nums[i])
        dfs(i + 1)                        # 選 nums[i]
        path.pop()
    dfs(0)
    return res
```

和方法 1 的差別：方法 1 的每個**節點**是答案（2ⁿ 個節點），這裡只有**葉子**是答案（2ⁿ⁺¹ − 1 個節點）。好處是結構和 [0/1 背包](/articles/10/03_knapsack_01)、「每個元素有幾種選擇」的題目完全一致。

## 3. 位元遮罩

`mask` 的第 `i` 位是 1 ⇔ 選 `nums[i]`。`0` 到 `2ⁿ − 1` 每個整數恰好對應一個子集。

```python
def subsets_bitmask(nums):
    n = len(nums)
    return [[nums[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]
```

```cpp
vector<vector<int>> subsetsBitmask(const vector<int> &nums) {
    int n = nums.size();
    vector<vector<int>> res;
    for (int mask = 0; mask < (1 << n); mask++) {
        vector<int> sub;
        for (int i = 0; i < n; i++)
            if (mask >> i & 1) sub.push_back(nums[i]);
        res.push_back(sub);
    }
    return res;
}
```

最直接，也是[位元 DP](/articles/09/05_bit_dp) 的基礎（遮罩就是狀態）。`n` 超過 30 時 `1 << n` 在 C++ 會溢位，但那時 2ⁿ 本來就枚舉不完。

**枚舉某個遮罩的所有子遮罩**是常見的延伸：

```python
def submasks(mask):
    """由大到小列出 mask 的所有子遮罩（含 0）。"""
    out, sub = [], mask
    while True:
        out.append(sub)
        if sub == 0:
            break
        sub = (sub - 1) & mask
    return out
```

對所有遮罩各自枚舉子遮罩，總共是 3ⁿ（每個元素：不在 mask、在 mask 不在 sub、都在）。

## 4. 逐步擴增

從 `[[]]` 開始；每處理一個數 `x`，就把現有的每個子集複製一份、加上 `x`。

<array-viz data-id="subsets-cascade"></array-viz>

```python
def subsets_cascade(nums):
    res = [[]]
    for x in nums:
        res += [s + [x] for s in res]
    return res
```

寫法最短，而且是「答案數量每一步加倍」這個事實的直接寫照。缺點是無法剪枝：所有子集都會被建出來。

## 5. Gray code

**Gray code** 的順序中，相鄰兩個遮罩只差一個位元。第 `i` 個是 `i ^ (i >> 1)`。

<array-viz data-id="gray-code"></array-viz>

```python
def subsets_gray(nums):
    n = len(nums)
    res = []
    for i in range(1 << n):
        g = i ^ (i >> 1)
        res.append([nums[j] for j in range(n) if g >> j & 1])
    return res
```

用途在於**增量更新**：只需要每個子集的某個統計值（例如和）時，每一步只要加上或減掉一個數，O(1)，總共 O(2ⁿ) 而不是 O(n·2ⁿ)。

```python
def all_subset_sums_gray(nums):
    """回傳每個子集的和（按 Gray code 順序），總共 O(2^n)。"""
    n = len(nums)
    sums, cur, prev = [0], 0, 0
    for i in range(1, 1 << n):
        g = i ^ (i >> 1)
        j = (g ^ prev).bit_length() - 1    # 唯一改變的位元
        cur += nums[j] if g >> j & 1 else -nums[j]
        sums.append(cur)
        prev = g
    return sums
```

## 6. 顯式堆疊

把方法 1 的遞迴改成自己管理的堆疊，每個元素是 `(start, path)`。適合遞迴深度可能過深的語言或環境（雖然子集問題 n 通常很小）。

```python
def subsets_stack(nums):
    res = []
    stack = [(0, [])]
    while stack:
        start, path = stack.pop()
        res.append(path)
        for i in range(len(nums) - 1, start - 1, -1):   # 反向推入，讓彈出順序和遞迴相同
            stack.append((i + 1, path + [nums[i]]))
    return res
```

## 7. 分治

左半的所有子集 × 右半的所有子集（兩兩合併）就是全部的子集。

```python
def subsets_divide(nums):
    if len(nums) <= 1:
        return [[]] + ([nums[:]] if nums else [])
    mid = len(nums) // 2
    left, right = subsets_divide(nums[:mid]), subsets_divide(nums[mid:])
    return [a + b for a in left for b in right]
```

直接拿來列出子集沒有優勢，但**拆成兩半**的思路是**折半搜尋**的核心：n = 40 時 2⁴⁰ 太多，但兩邊各 2²⁰ 可以處理，再用排序 + 雙指標 / 二分把兩邊組合起來。

### 例題：[1755. Closest Subsequence Sum](https://leetcode.com/problems/closest-subsequence-sum/)

`n ≤ 40`，選一個子序列，讓和最接近 `goal`。兩半各自列出所有子集和（可以用方法 5 的 O(2^(n/2))），排序右半，對左半的每個和二分搜尋右半最接近 `goal − a` 的值。

```python
from bisect import bisect_left


def min_abs_difference(nums, goal):
    mid = len(nums) // 2
    left = all_subset_sums_gray(nums[:mid])
    right = sorted(all_subset_sums_gray(nums[mid:]))
    best = abs(goal)
    for a in left:
        k = bisect_left(right, goal - a)
        for j in (k - 1, k):
            if 0 <= j < len(right):
                best = min(best, abs(a + right[j] - goal))
    return best
```

## 8. 變形

### 有重複元素：[90. Subsets II](https://leetcode.com/problems/subsets-ii/)

先排序，讓相同的數相鄰。方法 1 中，**同一層**（同一個 `start` 的迴圈）遇到和前一個相同的數就跳過——它產生的子集和前一個完全一樣。

```python
def subsets_with_dup(nums):
    nums = sorted(nums)
    res, path = [], []

    def dfs(start):
        res.append(path[:])
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue                  # 同一層不選重複的值
            path.append(nums[i])
            dfs(i + 1)
            path.pop()
    dfs(0)
    return res
```

這種「同層去重」只有方法 1 的結構能自然做到，這也是它被當成首選的原因。

### 限制大小：[77. Combinations](https://leetcode.com/problems/combinations/)

只要大小為 k 的子集。方法 1 加上兩個剪枝：長度到 k 就停；剩下的元素不夠湊滿 k 就不用往下。

```python
def combine(n, k):
    res, path = [], []

    def dfs(start):
        if len(path) == k:
            res.append(path[:])
            return
        for i in range(start, n + 1 - (k - len(path)) + 1):   # 剩下的數至少要有 k - len(path) 個
            path.append(i)
            dfs(i + 1)
            path.pop()
    dfs(1)
    return res
```

位元遮罩做同一件事要枚舉全部 2ⁿ 再過濾，就浪費了。

## 9. 效能比較

所有方法都是 Θ(n·2ⁿ)，常數差異取決於語言與實作。想比較時可以自己跑：

```python
import time


def benchmark(n=16, repeat=3):
    nums = list(range(n))
    fns = [subsets_backtrack, subsets_binary, subsets_bitmask, subsets_cascade,
           subsets_gray, subsets_stack, subsets_divide]
    out = []
    for f in fns:
        best = float('inf')
        for _ in range(repeat):
            t0 = time.perf_counter()
            f(nums)
            best = min(best, time.perf_counter() - t0)
        out.append((f.__name__, best))
    return sorted(out, key=lambda x: x[1])
```

下表是在一台 Linux 雲端機器、CPython 3.11 上 `benchmark(n)` 跑一次的結果（取 3 次中最快的，單位毫秒），只用來看大致的量級：

| 方法 | n = 16 | n = 18 |
| --- | --- | --- |
| 分治 | 14 | 64 |
| 逐步擴增 | 16 | 67 |
| 選或不選 | 17 | 183 |
| 回溯（起點索引） | 30 | 172 |
| 顯式堆疊 | 32 | 124 |
| 位元遮罩 | 75 | 276 |
| Gray code（建出子集） | 103 | 306 |

規律：**逐步擴增**和**分治**最快，因為大部分工作在列表推導與串列串接，由 C 實作完成；**位元遮罩**和 **Gray code** 每個子集都要掃描 n 個位元，最慢（但 Gray code 只算統計值時是 O(2ⁿ)，見方法 5）。中間幾種的名次在不同 n、不同機器上會互換。C++ 中差距小得多。面試時選**最不容易寫錯、最容易延伸**的方法 1 即可。

## 10. 常見錯誤

1. **`res.append(path)` 沒有複製**：之後 `path` 被修改，所有答案都變成同一個串列。
2. **有重複元素卻沒排序**：同層去重依賴相同的值相鄰。
3. **同層去重寫成 `i > 0`**：會把「不同層的相同值」也跳過，少掉 `[1, 1]` 這種子集；要用 `i > start`。
4. **位元遮罩的優先順序**：`mask >> i & 1` 在 Python 和 C++ 中都是先位移再 AND，但寫成 `mask & 1 << i` 也可以；不確定時加括號。

## 練習

- [78](https://leetcode.com/problems/subsets/)、[90](https://leetcode.com/problems/subsets-ii/)、[77](https://leetcode.com/problems/combinations/)、[1755](https://leetcode.com/problems/closest-subsequence-sum/)（本篇例題）
- [89. Gray Code](https://leetcode.com/problems/gray-code/)
- [1286. Iterator for Combination](https://leetcode.com/problems/iterator-for-combination/)
- [2044. Count Number of Maximum Bitwise-OR Subsets](https://leetcode.com/problems/count-number-of-maximum-bitwise-or-subsets/)
- 技巧課程：[子集・選或不選](/patterns/bt-subset)
