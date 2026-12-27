---
title: 01-6. 堆疊與佇列的實作
order: 6
description: 以陣列實作堆疊，以環狀陣列與鏈結串列實作佇列，並分析各操作的時間成本
tags:
  - 堆疊
  - 佇列
  - 環狀佇列
  - 基礎
date: '2026-12-06'
draft: false
---

# 堆疊與佇列的實作

- **堆疊**（stack）：後進先出（LIFO）。只在**頂端**放入、取出。
- **佇列**（queue）：先進先出（FIFO）。從**尾端**放入、從**前端**取出。

本篇說明兩者的**實作**；括號配對、單調堆疊、BFS 等**應用**見[第 6 章](/articles/06/00_introduction)。

## 1. 以陣列實作堆疊

陣列在尾端加入、移除都是（均攤）O(1)，所以直接把陣列的尾端當成堆疊頂端。

```python
class ArrayStack:
    def __init__(self):
        self._data = []

    def push(self, x):
        self._data.append(x)

    def pop(self):
        if not self._data:
            raise IndexError('pop from empty stack')
        return self._data.pop()

    def top(self):
        if not self._data:
            raise IndexError('top from empty stack')
        return self._data[-1]

    def __len__(self):
        return len(self._data)
```

## 2. 以陣列實作佇列的限制

如果用陣列的**前端**取出（`list.pop(0)`），後面的元素全部要往前搬，O(n)。兩種 O(1) 的做法：

### 實作一：環狀陣列

固定大小的陣列，用 `head` 指向前端、`size` 記錄個數，尾端位置是 `(head + size) % 容量`。索引走到尾巴就**繞回開頭**，空間可以重複使用。

### 例題：[622. Design Circular Queue](https://leetcode.com/problems/design-circular-queue/)

```python
class MyCircularQueue:
    def __init__(self, k):
        self.data = [0] * k
        self.head = 0                        # 前端的位置
        self.size = 0

    def en_queue(self, value):
        if self.is_full():
            return False
        self.data[(self.head + self.size) % len(self.data)] = value
        self.size += 1
        return True

    def de_queue(self):
        if self.is_empty():
            return False
        self.head = (self.head + 1) % len(self.data)
        self.size -= 1
        return True

    def front(self):
        return -1 if self.is_empty() else self.data[self.head]

    def rear(self):
        return -1 if self.is_empty() else self.data[(self.head + self.size - 1) % len(self.data)]

    def is_empty(self):
        return self.size == 0

    def is_full(self):
        return self.size == len(self.data)
```

用 `size` 而不是只用 `head`、`tail` 兩個指標，可以避免「空」和「滿」時 `head == tail` 分不清楚的問題。

C++ 版本：

```cpp
class MyCircularQueue {
    vector<int> data;
    int head = 0, sz = 0;
public:
    MyCircularQueue(int k) : data(k) {}
    bool enQueue(int v) {
        if (isFull()) return false;
        data[(head + sz) % data.size()] = v;
        sz++;
        return true;
    }
    bool deQueue() {
        if (isEmpty()) return false;
        head = (head + 1) % data.size();
        sz--;
        return true;
    }
    int Front() { return isEmpty() ? -1 : data[head]; }
    int Rear() { return isEmpty() ? -1 : data[(head + sz - 1) % data.size()]; }
    bool isEmpty() { return sz == 0; }
    bool isFull() { return sz == (int)data.size(); }
};
```

### 實作二：鏈結串列

記住頭、尾兩個節點：從尾端加入、從頭端取出，都只改一兩個指標，O(1)，而且沒有容量限制。

```python
class _Node:
    __slots__ = ('val', 'next')

    def __init__(self, val):
        self.val, self.next = val, None


class LinkedQueue:
    def __init__(self):
        self._head = self._tail = None
        self._size = 0

    def push(self, x):
        node = _Node(x)
        if self._tail:
            self._tail.next = node
        else:
            self._head = node                # 原本是空的
        self._tail = node
        self._size += 1

    def pop(self):
        if not self._head:
            raise IndexError('pop from empty queue')
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None                # 變空了，尾也要清掉
        self._size -= 1
        return node.val

    def __len__(self):
        return self._size
```

Python 實務上直接用 `collections.deque`，它是用區塊串起來的雙向結構，兩端操作都是 O(1)。

## 3. 比較

| | 堆疊 | 佇列 |
|---|---|---|
| 取出順序 | 最後放入的 | 最先放入的 |
| Python | `list` 的 `append`／`pop` | `collections.deque` 的 `append`／`popleft` |
| C++ | `stack`（或 `vector`） | `queue`（或 `deque`） |
| 典型應用 | 括號、DFS、復原、單調堆疊 | BFS、排程、緩衝區 |

用兩個堆疊實作佇列、用佇列實作堆疊的題目，在[設計題](/articles/06/05_design_problems)。

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 堆疊的放入、取出、查看頂端 | O(1)（動態陣列為均攤） | O(n) |
| 環狀佇列的放入、取出 | O(1) | O(容量) |
| 鏈結串列佇列的放入、取出 | O(1) | O(n) |

## 5. 常見錯誤

1. **用 `list.pop(0)` 當佇列**：每次 O(n)。
2. **環狀佇列的尾端位置算錯**：尾端（最後一個元素）是 `(head + size − 1) % 容量`，下一個空位是 `(head + size) % 容量`。
3. **鏈結佇列取出最後一個元素時沒有清掉 tail**：之後的 `push` 會接到一個已經移除的節點後面。
4. **對空容器取值**：先檢查是否為空。

## 練習

- [622](https://leetcode.com/problems/design-circular-queue/)（本篇例題）
- [232. Implement Queue using Stacks](https://leetcode.com/problems/implement-queue-using-stacks/)、[225. Implement Stack using Queues](https://leetcode.com/problems/implement-stack-using-queues/)：見[設計題](/articles/06/05_design_problems)
- [20. Valid Parentheses](https://leetcode.com/problems/valid-parentheses/)：堆疊的第一個應用

下一篇：[01-7 堆積與堆積排序](/articles/01/07_heap)。
