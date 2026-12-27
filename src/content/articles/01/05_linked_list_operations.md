---
title: 01-5. 鏈結串列的基本操作
order: 5
description: 以虛擬頭節點統一邊界情況，實作插入、刪除、反轉與合併，並實作雙向鏈結串列與雙端佇列
tags:
  - 鏈結串列
  - 雙向鏈結串列
  - 雙端佇列
  - 指標
date: '2026-12-06'
draft: false
---

# 鏈結串列的基本操作

鏈結串列的操作以**修改指標**為核心，實作時遵循兩個原則：

1. **虛擬頭節點**（dummy）：在頭節點之前加入一個不存放資料的節點，使「刪除第一個節點」與「在最前面插入」不需要特別處理。
2. **先保存、後修改**：會被覆蓋的指標必須先儲存，再進行修改。

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def build(values):
    dummy = tail = ListNode()
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out
```

## 1. 插入與刪除

在節點 `prev` 後面插入新節點：**先接新節點的 next，再改 prev 的 next**（順序反了會遺失後面的串列）。

```python
def insert_after(prev, val):
    node = ListNode(val, prev.next)          # 1. 新節點先指向原本的下一個
    prev.next = node                         # 2. 再讓 prev 指向新節點
    return node
```

### 例題 1：[203. Remove Linked List Elements](https://leetcode.com/problems/remove-linked-list-elements/)

刪除所有值等於 `val` 的節點。用虛擬頭節點，頭節點要刪時也不用特別處理。

```python
def remove_elements(head, val):
    dummy = ListNode(0, head)
    prev = dummy
    while prev.next:
        if prev.next.val == val:
            prev.next = prev.next.next       # 跳過它；prev 不動，因為新的 next 也要檢查
        else:
            prev = prev.next
    return dummy.next
```

## 2. 反轉

### 例題 2：[206. Reverse Linked List](https://leetcode.com/problems/reverse-linked-list/)

逐一把箭頭轉向。用 `prev`、`cur` 兩個指標，每一步：存下 `cur.next`、把 `cur.next` 指向 `prev`、兩個指標往前移。

```python
def reverse_list(head):
    prev, cur = None, head
    while cur:
        nxt = cur.next                       # 先存起來，等一下要改 cur.next
        cur.next = prev
        prev, cur = cur, nxt
    return prev
```

C++ 版本：

```cpp
struct ListNode {
    int val;
    ListNode* next;
    ListNode(int v, ListNode* n = nullptr) : val(v), next(n) {}
};

ListNode* reverseList(ListNode* head) {
    ListNode *prev = nullptr, *cur = head;
    while (cur) {
        ListNode* nxt = cur->next;
        cur->next = prev;
        prev = cur;
        cur = nxt;
    }
    return prev;
}
```

### 例題 3：[92. Reverse Linked List II](https://leetcode.com/problems/reverse-linked-list-ii/)

只反轉第 `left` 到第 `right` 個節點（從 1 開始）。找到區段前一個節點 `before`，然後把區段裡的節點**逐一搬到 `before` 後面**（頭插法）。

```python
def reverse_between(head, left, right):
    dummy = ListNode(0, head)
    before = dummy
    for _ in range(left - 1):
        before = before.next
    cur = before.next                        # 區段的第一個，反轉後會變成最後一個
    for _ in range(right - left):
        moved = cur.next                     # 把 cur 後面那個搬到 before 後面
        cur.next = moved.next
        moved.next = before.next
        before.next = moved
    return dummy.next
```

## 3. 合併

### 例題 4：[21. Merge Two Sorted Lists](https://leetcode.com/problems/merge-two-sorted-lists/)

合併兩個排序好的串列。用虛擬頭節點當結果的起點，每次接上較小的那個。

```python
def merge_two_lists(a, b):
    dummy = tail = ListNode()
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b                       # 剩下的直接接上
    return dummy.next
```

## 4. 雙向鏈結串列與雙端佇列

每個節點多存一個 `prev`，就能從任何一個節點往前、往後走，而且**刪除任何已知的節點都是 O(1)**（不需要先找到它的前一個）。加上頭尾兩個**哨兵**節點，所有插入刪除都沒有特殊情況。

### 例題 5：[641. Design Circular Deque](https://leetcode.com/problems/design-circular-deque/)

設計一個容量為 `k` 的雙端佇列。

```python
class _DNode:
    __slots__ = ('val', 'prev', 'next')

    def __init__(self, val=None):
        self.val = val
        self.prev = self.next = None


class MyCircularDeque:
    def __init__(self, k):
        self.cap, self.size = k, 0
        self.head, self.tail = _DNode(), _DNode()          # 哨兵
        self.head.next, self.tail.prev = self.tail, self.head

    def _insert_between(self, a, b, val):
        node = _DNode(val)
        node.prev, node.next = a, b
        a.next = b.prev = node

    def _unlink(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def insert_front(self, value):
        if self.is_full():
            return False
        self._insert_between(self.head, self.head.next, value)
        self.size += 1
        return True

    def insert_last(self, value):
        if self.is_full():
            return False
        self._insert_between(self.tail.prev, self.tail, value)
        self.size += 1
        return True

    def delete_front(self):
        if self.is_empty():
            return False
        self._unlink(self.head.next)
        self.size -= 1
        return True

    def delete_last(self):
        if self.is_empty():
            return False
        self._unlink(self.tail.prev)
        self.size -= 1
        return True

    def get_front(self):
        return -1 if self.is_empty() else self.head.next.val

    def get_rear(self):
        return -1 if self.is_empty() else self.tail.prev.val

    def is_empty(self):
        return self.size == 0

    def is_full(self):
        return self.size == self.cap
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 插入、刪除（已知前一個節點） | O(1) | O(1) |
| 依位置或值搜尋 | O(n) | O(1) |
| 反轉 | O(n) | O(1) |
| 合併兩條已排序的串列 | O(m + n) | O(1) |
| 雙端佇列的兩端操作 | O(1) | O(1) |

## 6. 常見錯誤

1. **改指標的順序錯**：先覆蓋了 `prev.next`，就找不到原本的下一個節點。
2. **刪除後指標前進**：刪掉 `prev.next` 之後，新的 `prev.next` 還沒檢查，`prev` 不能動。
3. **沒有虛擬頭節點**：要額外處理「頭節點被刪除／改變」。
4. **存取 `None.next`**：迴圈條件要確認節點不是 `None`。
5. **雙向串列只改了一個方向的指標**。

## 練習

- [203](https://leetcode.com/problems/remove-linked-list-elements/)、[206](https://leetcode.com/problems/reverse-linked-list/)、[92](https://leetcode.com/problems/reverse-linked-list-ii/)、[21](https://leetcode.com/problems/merge-two-sorted-lists/)、[641](https://leetcode.com/problems/design-circular-deque/)（本篇例題）
- [876](https://leetcode.com/problems/middle-of-the-linked-list/)、[141](https://leetcode.com/problems/linked-list-cycle/)：[快慢指標](/articles/03/04_same_direction_two_pointers)
- 更多鏈結串列題：[第 5 章](/articles/05/01_basic_operations)
- 技巧課程：[鏈結串列指標](/patterns/list-pointer)

下一篇：[01-6 堆疊與佇列的實作](/articles/01/06_stack_and_queue)。
