---
title: 06-2. 單調堆疊：下一個更大元素
order: 2
description: 以單調遞減的堆疊求每個元素右側第一個更大的元素；整理方向與大小關係的四種變形、環狀陣列與串流版本
tags:
  - 單調堆疊
  - 堆疊
  - Next Greater Element
date: '2026-12-06'
draft: false
---

# 單調堆疊：下一個更大元素

問題：對陣列每個位置 `i`，找**右邊第一個比 `nums[i]` 大**的元素（或它的位置）。暴力是每個位置往右掃，`O(n²)`。

**單調堆疊**由左至右掃描，堆疊中保存**尚未找到答案**的位置。

- 新元素 `x` 進來時，堆疊頂端如果比 `x` 小，`x` 即為其答案，將其彈出並記錄；重複此步驟直到頂端 ≥ `x`。
- 將 `x` 推入堆疊，等待後續元素。

堆疊中的值**由底至頂保持非嚴格遞減**，因此稱為單調堆疊。每個位置最多推入與彈出各一次，總時間為 `O(n)`。

<array-viz data-id="monostack-next-greater"></array-viz>

## 1. 模板

```python
def next_greater(nums):
    """回傳每個位置右邊第一個更大的值，沒有就是 -1。"""
    ans = [-1] * len(nums)
    stack = []                               # 存索引，對應的值由底到頂遞減
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            ans[stack.pop()] = x             # x 是它右邊第一個更大的
        stack.append(i)
    return ans
```

C++ 版本：

```cpp
vector<int> nextGreater(const vector<int>& nums) {
    vector<int> ans(nums.size(), -1);
    vector<int> st;                          // 用 vector 當堆疊，方便看頂端
    for (int i = 0; i < (int)nums.size(); i++) {
        while (!st.empty() && nums[st.back()] < nums[i]) {
            ans[st.back()] = nums[i];
            st.pop_back();
        }
        st.push_back(i);
    }
    return ans;
}
```

**正確性**：位置 `j` 被 `i` 彈出時，`j` 和 `i` 之間的元素都已經被彈出或比 `nums[j]` 小（否則 `j` 早就被它們彈出了），所以 `nums[i]` 是 `j` 右邊**第一個**比它大的。

## 2. 四種變形

| 要找 | 比較（彈出條件） | 堆疊單調性（底→頂） |
|---|---|---|
| 右邊第一個**更大** | `nums[top] < x` | 遞減 |
| 右邊第一個**更小** | `nums[top] > x` | 遞增 |
| 右邊第一個**大於等於** | `nums[top] <= x` | 嚴格遞減 |
| **左邊**第一個更大 | 從右往左掃，或者：`x` 推入前，堆疊頂端就是答案 | — |

「左邊第一個更大」的另一種寫法：從左往右掃、彈出所有 `≤ x` 的元素之後，**堆疊頂端**（如果還有）就是 `x` 左邊第一個比它大的。同一次掃描可以同時求出左右兩邊的答案。

## 3. 例題

### 例題 1：[739. Daily Temperatures](https://leetcode.com/problems/daily-temperatures/)

每天要等幾天才會遇到更高的溫度？答案是位置的差，所以堆疊存索引。

```python
def daily_temperatures(temps):
    ans = [0] * len(temps)
    stack = []
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            ans[j] = i - j
        stack.append(i)
    return ans
```

### 例題 2：[496. Next Greater Element I](https://leetcode.com/problems/next-greater-element-i/)

`nums1` 是 `nums2` 的子集合（元素互不相同），對 `nums1` 的每個數，找它在 `nums2` 中右邊第一個更大的數。先對 `nums2` 跑一次模板，用字典記下每個值的答案。

```python
def next_greater_element(nums1, nums2):
    answer = dict(zip(nums2, next_greater(nums2)))
    return [answer[x] for x in nums1]
```

### 例題 3：[503. Next Greater Element II](https://leetcode.com/problems/next-greater-element-ii/)

**環狀**陣列：最後一個元素的下一個是第一個。把陣列**走兩圈**（索引取 `i % n`），第二圈只用來替第一圈還在等的元素找答案，不再推入。

```python
def next_greater_circular(nums):
    n = len(nums)
    ans = [-1] * n
    stack = []
    for i in range(2 * n):
        x = nums[i % n]
        while stack and nums[stack[-1]] < x:
            ans[stack.pop()] = x
        if i < n:
            stack.append(i)
    return ans
```

### 例題 4：[901. Online Stock Span](https://leetcode.com/problems/online-stock-span/)

股價一天一天進來，每次回傳「包含今天，往前連續有幾天的股價 ≤ 今天」。這是「**左邊**第一個更大」的串流版：堆疊存 `(價格, 這個價格吸收的天數)`，比今天低的全部彈出、把天數併進來。

```python
class StockSpanner:
    def __init__(self):
        self.stack = []                      # (price, span)，price 由底到頂遞減

    def next(self, price):
        span = 1
        while self.stack and self.stack[-1][0] <= price:
            span += self.stack.pop()[1]
        self.stack.append((price, span))
        return span
```

### 例題 5：[1019. Next Greater Node In Linked List](https://leetcode.com/problems/next-greater-node-in-linked-list/)

鏈結串列版本。先轉成陣列就和模板一樣。

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def next_larger_nodes(head):
    vals = []
    while head:
        vals.append(head.val)
        head = head.next
    return [0 if x == -1 else x for x in next_greater(vals)]
```

（題目保證節點值 ≥ 1，沒有答案時回傳 0，所以把 `-1` 換成 `0`。）

### 例題 6：[42. Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) 的堆疊解法

[第 3 章](/articles/03/03_opposite_two_pointers)用雙指標解過。堆疊的做法是**逐層**算：堆疊保持遞減，遇到比頂端高的柱子時，頂端就是一個「坑底」，它左邊（堆疊下一個）和右邊（目前的柱子）是兩面牆，可以接 `(min(左牆, 右牆) − 坑底高度) × 寬度` 的水。

```python
def trap_stack(height):
    water = 0
    stack = []
    for i, h in enumerate(height):
        while stack and height[stack[-1]] < h:
            bottom = stack.pop()
            if not stack:
                break                        # 左邊沒有牆，接不住水
            left = stack[-1]
            width = i - left - 1
            water += (min(height[left], h) - height[bottom]) * width
        stack.append(i)
    return water
```

### 例題 7：[316. Remove Duplicate Letters](https://leetcode.com/problems/remove-duplicate-letters/)

刪除重複字母，讓每個字母只出現一次，並且結果的**字典序最小**。維持一個遞增的堆疊：新字母比頂端小、而且頂端的字母**後面還會出現**，就把頂端彈掉（以後再放回來會更好）。

```python
def remove_duplicate_letters(s):
    last = {ch: i for i, ch in enumerate(s)}   # 每個字母最後出現的位置
    stack, in_stack = [], set()
    for i, ch in enumerate(s):
        if ch in in_stack:
            continue
        while stack and stack[-1] > ch and last[stack[-1]] > i:
            in_stack.remove(stack.pop())
        stack.append(ch)
        in_stack.add(ch)
    return ''.join(stack)
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 單向掃描 | O(n) | O(n) |
| 環狀陣列 | O(n) | O(n) |
| 串流版本（單次操作） | 均攤 O(1) | O(n) |

## 5. 常見錯誤

1. **堆疊存值而不是索引**：需要距離（739）或需要回頭寫答案時，要存索引。
2. **嚴格／不嚴格比較用錯**：有重複值時，`<` 和 `<=` 的結果不同，要對照題目定義。
3. **環狀陣列第二圈還在推入**：堆疊會多出重複的位置。
4. **忘了處理掃描結束後堆疊裡剩下的元素**：它們沒有答案，要保留預設值。
5. **316 沒有檢查「後面還會出現」**：彈掉之後就再也放不回去了。

## 練習

- [739](https://leetcode.com/problems/daily-temperatures/)、[496](https://leetcode.com/problems/next-greater-element-i/)、[503](https://leetcode.com/problems/next-greater-element-ii/)、[901](https://leetcode.com/problems/online-stock-span/)、[1019](https://leetcode.com/problems/next-greater-node-in-linked-list/)、[42](https://leetcode.com/problems/trapping-rain-water/)、[316](https://leetcode.com/problems/remove-duplicate-letters/)（本篇例題）
- [402. Remove K Digits](https://leetcode.com/problems/remove-k-digits/)：和 316 同一招
- [907. Sum of Subarray Minimums](https://leetcode.com/problems/sum-of-subarray-minimums/)：每個數當最小值的範圍
- 技巧課程：[下一個更大元素](/patterns/next-greater)、[字典序最小](/patterns/lexicographic)

下一篇：[06-3 單調堆疊：最大矩形](/articles/06/03_rectangle_area)。
