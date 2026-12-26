---
title: 01-10. C++ 容器與 Python 對照
order: 10
description: vector、deque、list、set、map、unordered_map、priority_queue 各自的底層結構與操作成本，對照 Python 的 list、deque、dict、set、heapq 與 bisect，並整理解題時最常用的寫法與陷阱
tags:
  - C++
  - STL
  - Python
  - 容器
date: '2026-12-06'
draft: false
---

# C++ 容器與 Python 對照

這個網站以 Python 為主、關鍵模板附 C++。這一篇整理兩種語言的容器對照，讓你在兩邊切換時知道該用什麼。

## 1. 對照表

| 用途 | C++ | Python | 底層 | 主要操作成本 |
|---|---|---|---|---|
| 動態陣列 | `vector` | `list` | 動態陣列 | 尾端加入均攤 O(1)、索引 O(1)、中間插入 O(n) |
| 雙端佇列 | `deque` | `collections.deque` | 分塊陣列 | 兩端加入／移除 O(1) |
| 雙向鏈結串列 | `list` | （自己寫節點） | 雙向鏈結 | 已知位置插入／刪除 O(1) |
| 堆疊 | `stack`（或 `vector`） | `list` | — | O(1) |
| 佇列 | `queue` | `deque` | — | O(1) |
| 優先佇列 | `priority_queue`（**最大堆**） | `heapq`（**最小堆**） | 二元堆 | 加入／取出 O(log n) |
| 有序集合 | `set`、`multiset` | 排序 `list` + `bisect`，或 `sortedcontainers` | 紅黑樹 | O(log n) |
| 有序映射 | `map` | 同上 | 紅黑樹 | O(log n) |
| 雜湊集合 | `unordered_set` | `set` | 雜湊表 | 平均 O(1) |
| 雜湊映射 | `unordered_map` | `dict` | 雜湊表 | 平均 O(1) |

## 2. C++ 常用寫法

```cpp
// snippet
vector<int> v = {3, 1, 2};
v.push_back(4);
sort(v.begin(), v.end());                          // 1 2 3 4
auto it = lower_bound(v.begin(), v.end(), 3);      // 第一個 >= 3
int idx = it - v.begin();                          // 2

deque<int> dq;
dq.push_front(1); dq.push_back(2); dq.pop_front();

set<int> st = {5, 1, 3};
st.insert(4);
auto ge = st.lower_bound(2);                       // 第一個 >= 2 的元素：3
bool has = st.count(3);                            // 存不存在
int smallest = *st.begin(), largest = *st.rbegin();

map<string, int> cnt;
cnt["apple"]++;                                    // 不存在時自動建立為 0 再加 1

unordered_map<int, int> pos;
pos[42] = 7;
if (pos.find(42) != pos.end()) { /* 存在 */ }

priority_queue<int> maxHeap;                        // 最大堆
priority_queue<int, vector<int>, greater<int>> minHeap;
minHeap.push(5); minHeap.push(1);
int top = minHeap.top();                           // 1
```

## 3. Python 對應的寫法

```python
import bisect
import heapq
from collections import Counter, defaultdict, deque


def demo():
    v = [3, 1, 2]
    v.append(4)
    v.sort()                                       # [1, 2, 3, 4]
    idx = bisect.bisect_left(v, 3)                 # 第一個 >= 3 的位置：2

    dq = deque()
    dq.appendleft(1)
    dq.append(2)
    dq.popleft()

    st = sorted({5, 1, 3})                         # 沒有內建的有序集合：用排序串列
    bisect.insort(st, 4)                           # 插入並保持排序（O(n)）
    ge = st[bisect.bisect_left(st, 2)]             # 第一個 >= 2：3

    cnt = Counter()
    cnt['apple'] += 1                              # 不存在時視為 0
    groups = defaultdict(list)
    groups['a'].append(1)

    min_heap = []
    heapq.heappush(min_heap, 5)
    heapq.heappush(min_heap, 1)
    max_heap = []
    heapq.heappush(max_heap, -5)                   # 最大堆：存負數
    return idx, ge, cnt['apple'], min_heap[0], -max_heap[0]
```

## 4. 有序集合：C++ 的優勢

C++ 的 `set`／`map` 支援「**第一個 ≥ x 的元素**」「**前一個、後一個**」，而且插入刪除都是 O(log n)。這在很多題目很好用，例如 [220. Contains Duplicate III](https://leetcode.com/problems/contains-duplicate-iii/)：是否存在兩個索引差 ≤ `k`、值差 ≤ `t` 的數？維持一個大小 `k` 的滑動視窗集合，每次找「≥ x − t 的最小值」是否 ≤ x + t。

```cpp
bool containsNearbyAlmostDuplicate(const vector<int>& nums, int k, int t) {
    set<long long> window;
    for (int i = 0; i < (int)nums.size(); i++) {
        auto it = window.lower_bound((long long)nums[i] - t);
        if (it != window.end() && *it <= (long long)nums[i] + t) return true;
        window.insert(nums[i]);
        if (i >= k) window.erase(nums[i - k]);
    }
    return false;
}
```

Python 沒有內建有序集合。同一題可以用「**分桶**」的技巧達到 O(n)：值除以 `t + 1` 當成桶號，同一個桶裡的兩個數差一定 ≤ `t`，只需要再檢查相鄰兩個桶。

```python
def contains_nearby_almost_duplicate(nums, k, t):
    width = t + 1
    buckets = {}
    for i, x in enumerate(nums):
        b = x // width
        if b in buckets:
            return True
        if b - 1 in buckets and x - buckets[b - 1] <= t:
            return True
        if b + 1 in buckets and buckets[b + 1] - x <= t:
            return True
        buckets[b] = x
        if i >= k:
            del buckets[nums[i - k] // width]
    return False
```

（視窗裡每個桶最多只會有一個數：如果有兩個，前面就已經回傳 True 了。）

## 5. 常見陷阱

| 陷阱 | 說明 |
|---|---|
| C++ `map[key]` 會建立元素 | 只是想檢查存不存在時用 `count` 或 `find` |
| C++ 對空容器 `top()`、`front()` | 未定義行為，先檢查 `empty()` |
| C++ `priority_queue` 預設最大堆 | Python 的 `heapq` 是最小堆，剛好相反 |
| C++ 在迴圈中刪除元素 | 用 `it = s.erase(it)`，不要讓迭代器失效 |
| C++ `unordered_map` 的 key | `pair`、`vector` 沒有預設的雜湊函數 |
| Python `bisect.insort` | O(n)，大量插入會慢 |
| Python `list.pop(0)` | O(n)，佇列要用 `deque` |
| Python 預設參數用 `[]` | 會被所有呼叫共用 |

## 練習

- [220. Contains Duplicate III](https://leetcode.com/problems/contains-duplicate-iii/)（本篇例題）
- [981. Time Based Key-Value Store](https://leetcode.com/problems/time-based-key-value-store/)：`map` 的 `upper_bound`，或 Python 的 `bisect`
- [352. Data Stream as Disjoint Intervals](https://leetcode.com/problems/data-stream-as-disjoint-intervals/)：有序集合的進階用法

下一篇：[01-11 進階資料結構一覽](/articles/01/11_advanced_structures)。
