---
title: 06-5. 堆疊與佇列的設計題
order: 5
description: 最小堆疊、最大堆疊、堆疊與佇列的互相實作、BST 迭代器、巢狀串列扁平化與函式獨佔時間
tags:
  - 設計題
  - 堆疊
  - 佇列
  - 迭代器
date: '2026-12-06'
draft: false
---

# 堆疊與佇列的設計題

設計題的重點在於**組合適當的資料結構，使每個操作符合指定的時間複雜度**。本篇的題目皆由堆疊、佇列與堆積組合而成。

## 1. 堆疊的延伸

### 例題 1：[155. Min Stack](https://leetcode.com/problems/min-stack/)

支援 `push`、`pop`、`top`，以及 O(1) 的 `getMin`（目前所有元素的最小值）。

每個位置記下「**到這一層為止的最小值**」。彈出時，下面那層記錄的最小值自然就是新的最小值。

```python
class MinStack:
    def __init__(self):
        self.stack = []                      # (值, 到這一層為止的最小值)

    def push(self, val):
        cur_min = min(val, self.stack[-1][1]) if self.stack else val
        self.stack.append((val, cur_min))

    def pop(self):
        self.stack.pop()

    def top(self):
        return self.stack[-1][0]

    def get_min(self):
        return self.stack[-1][1]
```

C++ 版本：

```cpp
class MinStack {
    vector<pair<int, int>> st;               // (值, 到這一層為止的最小值)
public:
    void push(int val) { st.push_back({val, st.empty() ? val : min(val, st.back().second)}); }
    void pop() { st.pop_back(); }
    int top() { return st.back().first; }
    int getMin() { return st.back().second; }
};
```

### 例題 2：[716. Max Stack](https://leetcode.com/problems/max-stack/)（會員題）

除了堆疊的操作，還要 `peekMax`（最大值）和 `popMax`（移除最大值；有多個時移除**最靠近頂端**的那個）。

`popMax` 會從堆疊**中間**移除元素，前面的「每層記最小值」不再適用。做法：堆疊＋最大堆積，兩者都存 `(值, 編號)`，用**惰性刪除**：從其中一邊移除時，只把編號記到 `removed`，另一邊在碰到它時才真正捨棄。

```python
import heapq


class MaxStack:
    def __init__(self):
        self.stack = []                      # (值, 編號)
        self.heap = []                       # (−值, −編號)：值最大、編號最大（最靠近頂端）的在最上面
        self.removed = set()
        self.next_id = 0

    def push(self, x):
        self.stack.append((x, self.next_id))
        heapq.heappush(self.heap, (-x, -self.next_id))
        self.next_id += 1

    def _clean_stack(self):
        while self.stack and self.stack[-1][1] in self.removed:
            self.removed.discard(self.stack.pop()[1])

    def _clean_heap(self):
        while self.heap and -self.heap[0][1] in self.removed:
            self.removed.discard(-heapq.heappop(self.heap)[1])

    def pop(self):
        self._clean_stack()
        x, i = self.stack.pop()
        self.removed.add(i)                  # 堆積裡的那一筆等之後再丟
        return x

    def top(self):
        self._clean_stack()
        return self.stack[-1][0]

    def peek_max(self):
        self._clean_heap()
        return -self.heap[0][0]

    def pop_max(self):
        self._clean_heap()
        neg_x, neg_i = heapq.heappop(self.heap)
        self.removed.add(-neg_i)             # 堆疊裡的那一筆等之後再丟
        return -neg_x
```

`push`、`popMax`、`peekMax` 是 O(log n)（均攤），`top`、`pop` 均攤 O(1) 加上清理的成本——每個元素最多被清理一次。

## 2. 堆疊與佇列的互相實作

### 例題 3：[232. Implement Queue using Stacks](https://leetcode.com/problems/implement-queue-using-stacks/)

用兩個堆疊：`inbox` 收新元素，`outbox` 負責取出。`outbox` 空的時候，才把 `inbox` 全部倒進去——倒一次順序就反過來，最早進來的到了頂端。

```python
class MyQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []

    def push(self, x):
        self.inbox.append(x)

    def _move(self):
        if not self.outbox:                  # 只有 outbox 空了才倒，否則順序會亂
            while self.inbox:
                self.outbox.append(self.inbox.pop())

    def pop(self):
        self._move()
        return self.outbox.pop()

    def peek(self):
        self._move()
        return self.outbox[-1]

    def empty(self):
        return not self.inbox and not self.outbox
```

**均攤 O(1)**：每個元素最多被搬一次（從 `inbox` 到 `outbox`），所以 `n` 個操作總共 O(n)。

### 例題 4：[225. Implement Stack using Queues](https://leetcode.com/problems/implement-stack-using-queues/)

只用一個佇列：每次 `push` 新元素後，把它前面的所有元素依序從前端拿出、放回尾端，新元素就到了前端。`push` 是 O(n)，其他 O(1)。

```python
from collections import deque


class MyStack:
    def __init__(self):
        self.q = deque()

    def push(self, x):
        self.q.append(x)
        for _ in range(len(self.q) - 1):
            self.q.append(self.q.popleft())  # 把新元素轉到最前面

    def pop(self):
        return self.q.popleft()

    def top(self):
        return self.q[0]

    def empty(self):
        return not self.q
```

## 3. 迭代器：分段執行的走訪

### 例題 5：[173. Binary Search Tree Iterator](https://leetcode.com/problems/binary-search-tree-iterator/)

依中序（由小到大）逐一回傳 BST 的值，`next` 和 `hasNext` 均攤 O(1)，額外空間 O(樹高)。

這就是[迭代中序走訪](/articles/06/01_iterative_dfs)拆成一步一步：堆疊裡存「往左走時經過、還沒處理的節點」。

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


class BSTIterator:
    def __init__(self, root):
        self.stack = []
        self._push_left(root)

    def _push_left(self, node):
        while node:
            self.stack.append(node)
            node = node.left

    def next(self):
        node = self.stack.pop()
        self._push_left(node.right)          # 處理完它，輪到右子樹的最左邊
        return node.val

    def has_next(self):
        return bool(self.stack)
```

### 例題 6：[341. Flatten Nested List Iterator](https://leetcode.com/problems/flatten-nested-list-iterator/)

巢狀串列（例如 `[1, [4, [6]]]`），依序回傳所有整數。題目給的介面是 `NestedInteger`，這裡用 Python 的 `int` 和 `list` 代替，想法相同。

堆疊存「還沒處理的元素」，**反著**推入（第一個才會在頂端）。`has_next` 負責把頂端的串列展開，直到頂端是整數或堆疊空了。

```python
class NestedIterator:
    def __init__(self, nested_list):
        self.stack = list(reversed(nested_list))

    def has_next(self):
        while self.stack and isinstance(self.stack[-1], list):
            self.stack.extend(reversed(self.stack.pop()))   # 展開串列
        return bool(self.stack)

    def next(self):
        self.has_next()
        return self.stack.pop()
```

注意空串列 `[]`：展開後什麼都沒推入，迴圈會繼續看下一個，所以 `[[], [[]]]` 會正確地回傳「沒有下一個」。

## 4. 用堆疊模擬呼叫

### 例題 7：[636. Exclusive Time of Functions](https://leetcode.com/problems/exclusive-time-of-functions/)

單執行緒的 CPU 執行 `n` 個函式，log 的格式是 `"id:start:時間"` 或 `"id:end:時間"`（`end` 的時間是**該時間單位的結尾**）。求每個函式的**獨佔時間**（不包含它呼叫的其他函式）。

呼叫堆疊就是堆疊：`start` 時，原本在頂端的函式暫停，把它到目前為止的時間結算；`end` 時彈出，結算這段時間。用 `prev` 記錄「上一個時間點」。

```python
def exclusive_time(n, logs):
    ans = [0] * n
    stack = []
    prev = 0
    for log in logs:
        fid, kind, t = log.split(':')
        fid, t = int(fid), int(t)
        if kind == 'start':
            if stack:
                ans[stack[-1]] += t - prev   # 正在跑的函式先結算到 t 之前
            stack.append(fid)
            prev = t
        else:
            ans[stack.pop()] += t - prev + 1 # end 包含第 t 個時間單位
            prev = t + 1
    return ans
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 最小堆疊 | O(1) | O(n) |
| 最大堆疊（延遲刪除） | 均攤 O(log n) | O(n) |
| 以堆疊實作佇列 | 均攤 O(1) | O(n) |
| BST 迭代器的 `next` | 均攤 O(1) | O(h) |
| 函式獨佔時間 | O(n) | O(n) |

## 6. 常見錯誤

1. **最小堆疊只用一個變數記最小值**：彈出最小值之後，不知道新的最小值是誰。
2. **用堆疊實作佇列時每次都倒**：只有 `outbox` 空了才能倒，否則順序錯亂。
3. **惰性刪除忘了在讀取前清理**：`top` 或 `peekMax` 會回傳已經刪除的元素。
4. **迭代器在建構時就展開全部**：空間是 O(n)，不符合題目「O(樹高)」的要求。
5. **636 題 end 的時間少算 1**：`end` 時間是該單位的結尾，長度要 +1。

## 練習

- [155](https://leetcode.com/problems/min-stack/)、[716](https://leetcode.com/problems/max-stack/)、[232](https://leetcode.com/problems/implement-queue-using-stacks/)、[225](https://leetcode.com/problems/implement-stack-using-queues/)、[173](https://leetcode.com/problems/binary-search-tree-iterator/)、[341](https://leetcode.com/problems/flatten-nested-list-iterator/)、[636](https://leetcode.com/problems/exclusive-time-of-functions/)（本篇例題）
- [622. Design Circular Queue](https://leetcode.com/problems/design-circular-queue/)：用固定大小的陣列和兩個指標
- [1472. Design Browser History](https://leetcode.com/problems/design-browser-history/)：一個陣列加一個目前位置

回到[本章總覽](/articles/06/00_introduction)。
