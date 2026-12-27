---
title: 05-1. 鏈結串列的典型問題
order: 1
description: 去除重複、求交點、判斷回文、排序、k 個一組反轉、兩數相加與複製隨機指標；皆分解為定位、保存、修改與重新連接四個步驟
tags:
  - 鏈結串列
  - 指標
  - 雙指標
date: '2026-12-06'
draft: false
---

# 鏈結串列的典型問題

基本操作（插入、刪除、反轉、合併、虛擬頭節點）在[第 1 章](/articles/01/05_linked_list_operations)，快慢指標在[第 3 章](/articles/03/04_same_direction_two_pointers)。本篇說明組合這些操作的典型問題。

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


def reverse(head):
    prev = None
    while head:
        head.next, prev, head = prev, head, head.next
    return prev
```

## 1. 去除重複

### 例題 1：[83. Remove Duplicates from Sorted List](https://leetcode.com/problems/remove-duplicates-from-sorted-list/)

排序串列，每個值只保留一個。

```python
def delete_duplicates(head):
    cur = head
    while cur and cur.next:
        if cur.next.val == cur.val:
            cur.next = cur.next.next         # 跳過重複的；cur 不動，繼續檢查新的 next
        else:
            cur = cur.next
    return head
```

### 例題 2：[82. Remove Duplicates from Sorted List II](https://leetcode.com/problems/remove-duplicates-from-sorted-list-ii/)

只要重複，**全部**刪除。頭節點可能被刪，用虛擬頭節點。`prev` 停在「確定保留」的最後一個節點。

```python
def delete_all_duplicates(head):
    dummy = ListNode(0, head)
    prev = dummy
    while prev.next:
        cur = prev.next
        if cur.next and cur.next.val == cur.val:
            v = cur.val
            while cur and cur.val == v:
                cur = cur.next               # 跳過這一整段相同的值
            prev.next = cur
        else:
            prev = cur
    return dummy.next
```

## 2. 處理兩條串列

### 例題 3：[160. Intersection of Two Linked Lists](https://leetcode.com/problems/intersection-of-two-linked-lists/)

兩條串列從某個節點開始合在一起（共用之後的所有節點），找出那個節點；沒有就回傳 `None`。

兩個指標各走一條，走到底就**換到另一條的開頭**。兩個指標都走了 `a + b` 步（a、b 是兩條各自的長度），所以必定會同時到達交點（或同時變成 `None`）。

```python
def get_intersection_node(head_a, head_b):
    p, q = head_a, head_b
    while p is not q:
        p = p.next if p else head_b
        q = q.next if q else head_a
    return p
```

### 例題 4：[2. Add Two Numbers](https://leetcode.com/problems/add-two-numbers/)

兩個數字以**反向**存在串列裡（個位數在前），回傳它們的和（同樣格式）。像直式加法一樣逐位相加、處理進位。

```python
def add_two_numbers(l1, l2):
    dummy = tail = ListNode()
    carry = 0
    while l1 or l2 or carry:
        s = carry + (l1.val if l1 else 0) + (l2.val if l2 else 0)
        carry, digit = divmod(s, 10)
        tail.next = ListNode(digit)
        tail = tail.next
        l1 = l1.next if l1 else None
        l2 = l2.next if l2 else None
    return dummy.next
```

迴圈條件包含 `carry`：最後還有進位時，要多一個節點（例如 5 + 5 = 10）。

## 3. 結合快慢指標與反轉

### 例題 5：[234. Palindrome Linked List](https://leetcode.com/problems/palindrome-linked-list/)

O(1) 額外空間判斷是不是回文。快慢指標找到中點，**反轉後半段**，從兩端往中間比較。

```python
def is_palindrome(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    second = reverse(slow)                   # 後半段反轉（奇數長度時中間那個也在後半段，不影響比較）
    p, q = head, second
    ok = True
    while q:
        if p.val != q.val:
            ok = False
            break
        p, q = p.next, q.next
    reverse(second)                          # 還原，不要破壞輸入
    return ok
```

### 例題 6：[148. Sort List](https://leetcode.com/problems/sort-list/)

`O(n log n)` 排序鏈結串列。鏈結串列不能隨機存取，快速排序不好做，**合併排序**最適合：快慢指標切成兩半、各自排序、[合併](/articles/01/05_linked_list_operations)。

```python
def sort_list(head):
    if not head or not head.next:
        return head
    slow, fast = head, head.next             # fast 先走一步，讓 slow 停在前半段的最後一個
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    second = slow.next
    slow.next = None                         # 切斷
    a, b = sort_list(head), sort_list(second)
    dummy = tail = ListNode()
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next
```

## 4. 分段反轉

### 例題 7：[25. Reverse Nodes in k-Group](https://leetcode.com/problems/reverse-nodes-in-k-group/)

每 `k` 個節點一組反轉，最後不足 `k` 個的保持原樣。

對每一組：先確認後面還有 `k` 個；記住這組的前一個節點 `prev` 和這組的第一個節點 `first`（反轉後它變成最後一個）；反轉這 `k` 個；把反轉後的這段接回 `prev` 和下一組之間。

```python
def reverse_k_group(head, k):
    dummy = ListNode(0, head)
    prev = dummy
    while True:
        check = prev
        for _ in range(k):
            check = check.next
            if not check:
                return dummy.next            # 不足 k 個，結束
        first = prev.next
        nxt_group = check.next
        node, back = first, nxt_group        # 反轉這 k 個，最後一個接到下一組
        for _ in range(k):
            node.next, back, node = back, node, node.next
        prev.next = back                     # back 現在是這組反轉後的頭
        prev = first                         # first 變成這組的尾，是下一組的 prev
```

C++ 版本：

```cpp
struct ListNode {
    int val;
    ListNode* next;
    ListNode(int v, ListNode* n = nullptr) : val(v), next(n) {}
};

ListNode* reverseKGroup(ListNode* head, int k) {
    ListNode dummy(0, head);
    ListNode* prev = &dummy;
    while (true) {
        ListNode* check = prev;
        for (int i = 0; i < k; i++) {
            check = check->next;
            if (!check) return dummy.next;
        }
        ListNode *first = prev->next, *nextGroup = check->next;
        ListNode *node = first, *back = nextGroup;
        for (int i = 0; i < k; i++) {
            ListNode* nx = node->next;
            node->next = back;
            back = node;
            node = nx;
        }
        prev->next = back;
        prev = first;
    }
}
```

## 5. 深層複製

### 例題 8：[138. Copy List with Random Pointer](https://leetcode.com/problems/copy-list-with-random-pointer/)

每個節點除了 `next` 還有一個 `random` 指向任意節點（或 `None`），做一份**深拷貝**。用雜湊表記住「原節點 → 新節點」：第一遍建所有新節點，第二遍接上 `next` 和 `random`。

```python
class RandomNode:
    def __init__(self, val, next=None, random=None):
        self.val, self.next, self.random = val, next, random


def copy_random_list(head):
    clone = {None: None}
    node = head
    while node:
        clone[node] = RandomNode(node.val)
        node = node.next
    node = head
    while node:
        clone[node].next = clone[node.next]
        clone[node].random = clone[node.random]
        node = node.next
    return clone[head]
```

（還有一個 O(1) 額外空間的做法：把每個新節點先插在原節點後面，利用「新節點 = 原節點.next」代替雜湊表，最後再拆開。）

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 去除重複、反轉、回文判定 | O(n) | O(1) |
| 求交點 | O(m + n) | O(1) |
| 排序（合併排序） | O(n log n) | O(log n) |
| 兩數相加 | O(max(m, n)) | O(1)（不含輸出） |
| 複製隨機指標 | O(n) | O(n) |

## 7. 常見錯誤

1. **刪除後指標前進**：刪掉 `cur.next` 之後，新的 `cur.next` 還沒檢查。
2. **切成兩半時沒有切斷**：`slow.next = None`，否則合併排序會無窮遞迴。
3. **兩數相加忘了最後的進位**。
4. **k 個一組沒有先檢查長度**：最後不足 k 個時不能反轉。
5. **判斷回文後沒有還原**：輸入被改壞，後續使用會出錯。

## 練習

- [83](https://leetcode.com/problems/remove-duplicates-from-sorted-list/)、[82](https://leetcode.com/problems/remove-duplicates-from-sorted-list-ii/)、[160](https://leetcode.com/problems/intersection-of-two-linked-lists/)、[2](https://leetcode.com/problems/add-two-numbers/)、[234](https://leetcode.com/problems/palindrome-linked-list/)、[148](https://leetcode.com/problems/sort-list/)、[25](https://leetcode.com/problems/reverse-nodes-in-k-group/)、[138](https://leetcode.com/problems/copy-list-with-random-pointer/)（本篇例題）
- [24. Swap Nodes in Pairs](https://leetcode.com/problems/swap-nodes-in-pairs/)：k = 2 的特例
- [143. Reorder List](https://leetcode.com/problems/reorder-list/)：找中點＋反轉＋交錯合併
- 技巧課程：[鏈結串列指標](/patterns/list-pointer)

下一篇：[05-2 LRU 與 LFU 的完整實作](/articles/05/02_lru_lfu_cache)。
