---
title: 01-11. 進階資料結構一覽與稀疏表
order: 11
description: 字典樹、並查集、單調堆疊與佇列、樹狀陣列、線段樹、跳躍表、稀疏表各自解決什麼問題、去哪一章學；並完整實作本站其他地方沒有的稀疏表（靜態區間最小值）
tags:
  - 資料結構
  - 稀疏表
  - 區間最值
date: '2026-12-06'
draft: false
---

# 進階資料結構一覽與稀疏表

基本資料結構（陣列、鏈結串列、雜湊表、堆、樹、圖）之上，還有一些為**特定操作**設計的結構。這一篇是索引：每個結構解決什麼問題、去哪裡學。最後完整介紹其他章沒有的**稀疏表**。

| 結構 | 解決的問題 | 時間 | 文章 |
|---|---|---|---|
| 字典樹（Trie） | 前綴查詢、字串集合、最大 XOR | O(字串長度) | [11-5](/articles/11/05_trie) |
| 並查集 | 動態合併集合、問是否同組 | 近似 O(1) | [08-2](/articles/08/02_union_find)、[11-4](/articles/11/04_union_find) |
| 單調堆疊 | 每個元素左右第一個更大／更小 | 總共 O(n) | [06-2](/articles/06/02_next_greater_element) |
| 單調佇列 | 滑動視窗最大值、DP 轉移優化 | 總共 O(n) | [03-1](/articles/03/01_fixed_length_window)、[10-10](/articles/10/10_dp_with_sliding_window) |
| 樹狀陣列 | 單點修改＋前綴和 | O(log n) | [11-6](/articles/11/06_fenwick_tree_and_segment_tree) |
| 線段樹 | 區間修改＋區間查詢（和、最值…） | O(log n) | [11-6](/articles/11/06_fenwick_tree_and_segment_tree)、[11-7](/articles/11/07_segment_tree) |
| 跳躍表 | 有序集合（機率式的平衡） | 期望 O(log n) | [05-3](/articles/05/03_skip_list) |
| 稀疏表 | **靜態**陣列的區間最小／最大值 | 建表 O(n log n)，查詢 **O(1)** | 本篇 |

## 1. 稀疏表：O(1) 的區間最小值

**問題**：陣列**不會改變**，要回答很多次「`[l, r]` 的最小值」。

前綴和的「兩數相減」對最小值不適用。稀疏表的想法：預先算好**每個長度為 2 的次方**的區間最小值：

```
st[j][i] = min(nums[i], …, nums[i + 2^j − 1])
st[j][i] = min(st[j − 1][i], st[j − 1][i + 2^(j − 1)])     ← 兩個長度減半的區間
```

查詢 `[l, r]`：取 `k = ⌊log₂(r − l + 1)⌋`，用**兩個可能重疊**的長度 `2^k` 區間蓋住整段：

```
min(nums[l..r]) = min(st[k][l], st[k][r − 2^k + 1])
```

重疊沒關係，因為最小值重複算不影響結果（這叫**冪等**運算；和、乘積不行，所以稀疏表只適合最小值、最大值、gcd 這類）。

```python
class SparseTable:
    def __init__(self, nums, op=min):
        self.op = op
        n = len(nums)
        self.log = [0] * (n + 1)
        for i in range(2, n + 1):
            self.log[i] = self.log[i // 2] + 1
        self.st = [list(nums)]
        j = 1
        while (1 << j) <= n:
            prev, half = self.st[-1], 1 << (j - 1)
            self.st.append([op(prev[i], prev[i + half]) for i in range(n - (1 << j) + 1)])
            j += 1

    def query(self, l, r):
        """op(nums[l..r])，含兩端。"""
        k = self.log[r - l + 1]
        return self.op(self.st[k][l], self.st[k][r - (1 << k) + 1])
```

C++ 版本：

```cpp
struct SparseTable {
    vector<vector<int>> st;
    vector<int> lg;
    SparseTable(const vector<int>& a) {
        int n = a.size();
        lg.assign(n + 1, 0);
        for (int i = 2; i <= n; i++) lg[i] = lg[i / 2] + 1;
        st.push_back(a);
        for (int j = 1; (1 << j) <= n; j++) {
            st.push_back(vector<int>(n - (1 << j) + 1));
            for (int i = 0; i + (1 << j) <= n; i++)
                st[j][i] = min(st[j - 1][i], st[j - 1][i + (1 << (j - 1))]);
        }
    }
    int query(int l, int r) const {
        int k = lg[r - l + 1];
        return min(st[k][l], st[k][r - (1 << k) + 1]);
    }
};
```

### 例題：[2398. Maximum Number of Robots Within Budget](https://leetcode.com/problems/maximum-number-of-robots-within-budget/)

選**連續** `k` 個機器人，成本是 `max(chargeTimes) + k × sum(runningCosts)`，不超過 `budget`，求最大的 `k`。

`k` 越大成本越高（單調），可以[二分答案](/articles/04/02_binary_search_on_answer)；檢查某個 `k` 時，要快速算每個長度 `k` 的視窗的最大值——稀疏表 O(1) 查詢；總和用前綴和。

```python
from itertools import accumulate


def maximum_robots(charge_times, running_costs, budget):
    n = len(charge_times)
    st = SparseTable(charge_times, max)
    prefix = [0] + list(accumulate(running_costs))

    def ok(k):
        if k == 0:
            return True
        return any(st.query(i, i + k - 1) + k * (prefix[i + k] - prefix[i]) <= budget for i in range(n - k + 1))

    lo, hi = 0, n                            # 找最大的可行 k
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ok(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo
```

（這題也可以用[單調佇列＋滑動視窗](/articles/03/02_variable_length_window)做到 O(n)。）

## 2. 稀疏表 vs 線段樹

| | 稀疏表 | 線段樹 |
|---|---|---|
| 修改 | 不支援 | O(log n) |
| 查詢 | **O(1)** | O(log n) |
| 建表 | O(n log n) 時間與空間 | O(n) |
| 運算 | 只限冪等（min、max、gcd） | 任何可結合的運算 |

## 3. 常見錯誤

1. **用稀疏表算區間和**：重疊的部分會算兩次。
2. **`log` 用浮點數計算**：`math.log2` 在邊界可能有誤差，預先建整數表最安全。
3. **陣列會被修改**：稀疏表要整個重建，改用線段樹。

## 練習

- [2398](https://leetcode.com/problems/maximum-number-of-robots-within-budget/)（本篇例題）
- [239. Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/)：稀疏表也能做，但單調佇列更好
- 本章各結構對應文章中的練習題

回到[本章總覽](/articles/01/00_introduction)。
