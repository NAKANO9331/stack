---
title: 03-4. 同向雙指標與快慢指標
order: 4
description: 以讀寫分離在 O(1) 額外空間內原地整理陣列；以速度差求鏈結串列的中點、環與環的入口
tags:
  - 雙指標
  - 同向雙指標
  - 快慢指標
  - 原地演算法
date: '2026-12-06'
draft: false
---

# 同向雙指標與快慢指標

兩個指標由同一側出發、往相同方向移動，依分工分為兩類：

- **讀寫分離**：`fast` 負責讀取，`slow` 只在需要保留元素時寫入並前進。不變量：`slow` 左側始終為已處理完成的結果。
- **快慢指標**：兩個指標速度不同（例如一次走 1 步和 2 步），用速度差找出位置關係，最常用在鏈結串列。

## 1. 讀寫分離：原地修改陣列

<array-viz data-id="remove-duplicates"></array-viz>

不變量：**`nums[0:slow]` 是到目前為止的答案**。`fast` 掃過每個元素，決定要不要把它寫到 `nums[slow]`。

### 例題 1：[26. Remove Duplicates from Sorted Array](https://leetcode.com/problems/remove-duplicates-from-sorted-array/)

排序陣列原地去重，回傳去重後的長度 `k`，前 `k` 個元素是結果。

```python
def remove_duplicates(nums):
    if not nums:
        return 0
    slow = 1                                   # nums[0] 一定保留
    for fast in range(1, len(nums)):
        if nums[fast] != nums[slow - 1]:       # 和最後保留的數不同
            nums[slow] = nums[fast]
            slow += 1
    return slow
```

C++ 版本：

```cpp
int removeDuplicates(vector<int>& nums) {
    if (nums.empty()) return 0;
    int slow = 1;
    for (int fast = 1; fast < (int)nums.size(); fast++)
        if (nums[fast] != nums[slow - 1]) nums[slow++] = nums[fast];
    return slow;
}
```

### 例題 2：[80. Remove Duplicates from Sorted Array II](https://leetcode.com/problems/remove-duplicates-from-sorted-array-ii/)

每個數最多保留**兩個**。只要把比較對象從「最後一個保留的數」改成「倒數第二個保留的數」：如果 `nums[fast]` 和 `nums[slow − 2]` 不同，代表它在結果裡還沒出現兩次。

```python
def remove_duplicates_at_most_two(nums):
    slow = 0
    for x in nums:
        if slow < 2 or x != nums[slow - 2]:
            nums[slow] = x
            slow += 1
    return slow
```

把 `2` 換成 `k`，就是「每個數最多保留 `k` 個」的通用版。

### 例題 3：[27. Remove Element](https://leetcode.com/problems/remove-element/) 與 [283. Move Zeroes](https://leetcode.com/problems/move-zeroes/)

27：原地移除所有等於 `val` 的元素，回傳剩下的個數。283：把所有 0 移到最後，其他數保持相對順序。

```python
def remove_element(nums, val):
    slow = 0
    for x in nums:
        if x != val:
            nums[slow] = x
            slow += 1
    return slow


def move_zeroes(nums):
    slow = 0
    for fast in range(len(nums)):
        if nums[fast] != 0:
            nums[slow], nums[fast] = nums[fast], nums[slow]   # 交換，0 自然被換到後面
            slow += 1
```

### 例題 4：[88. Merge Sorted Array](https://leetcode.com/problems/merge-sorted-array/)

`nums1` 的前 `m` 個和 `nums2` 的 `n` 個都已排序，`nums1` 後面留了 `n` 個空位，把兩者原地合併到 `nums1`。

如果從前面開始寫，會蓋掉 `nums1` 還沒處理的數。**從後面開始寫**：比較兩邊的最大值，大的放到最後，後面的空位不會蓋到任何還沒處理的數。

```python
def merge(nums1, m, nums2, n):
    i, j = m - 1, n - 1
    for write in range(m + n - 1, -1, -1):
        if j < 0:
            break                                # nums2 用完了，nums1 剩下的已經在正確位置
        if i >= 0 and nums1[i] > nums2[j]:
            nums1[write] = nums1[i]
            i -= 1
        else:
            nums1[write] = nums2[j]
            j -= 1
```

### 例題 5：[392. Is Subsequence](https://leetcode.com/problems/is-subsequence/)

`s` 是不是 `t` 的子序列（依序出現，可以不連續）？`j` 走過 `t`，`i` 只在配對成功時前進。

```python
def is_subsequence(s, t):
    i = 0
    for ch in t:
        if i < len(s) and s[i] == ch:
            i += 1
    return i == len(s)
```

## 2. 快慢指標：鏈結串列

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next
```

### 例題 6：[876. Middle of the Linked List](https://leetcode.com/problems/middle-of-the-linked-list/)

`slow` 一次走 1 步、`fast` 一次走 2 步。`fast` 走到底時，`slow` 恰好在中間。節點數是偶數時，這個寫法回傳**第二個**中間節點（題目要求的就是這個）。

```python
def middle_node(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    return slow
```

### 例題 7：[141. Linked List Cycle](https://leetcode.com/problems/linked-list-cycle/) 與 [142. Linked List Cycle II](https://leetcode.com/problems/linked-list-cycle-ii/)

有環時，`fast` 每一步都比 `slow` 多走一格，進到環裡之後兩者的距離每步縮小 1，必定會相遇；沒有環時 `fast` 會走到 `None`。

找**環的入口**：設串列頭到入口距離 `a`，入口到相遇點距離 `b`，環長 `c`。相遇時 `slow` 走了 `a + b`，`fast` 走了 `2(a + b)`，`fast` 多走的 `a + b` 是在環上繞的圈數，所以 `a + b = k·c`（某個正整數 `k`），也就是 `a = k·c − b`。

從相遇點（入口往前 `b` 的位置）再走 `a = k·c − b` 步，總共離入口 `b + k·c − b = k·c`，恰好回到入口。所以：**一個指標從頭出發、一個從相遇點出發，同速前進，它們會在入口相遇**。

```python
def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


def detect_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            p = head
            while p is not slow:
                p = p.next
                slow = slow.next
            return p
    return None
```

### 例題 8：[19. Remove Nth Node From End of List](https://leetcode.com/problems/remove-nth-node-from-end-of-list/)

刪除倒數第 `n` 個節點。讓 `fast` 先走 `n` 步，之後兩個一起走；`fast` 走到最後一個節點時，`slow` 恰好在要刪除節點的前一個。用一個**虛擬頭節點**，就不用特別處理「刪的是第一個節點」。

```python
def remove_nth_from_end(head, n):
    dummy = ListNode(0, head)
    slow = fast = dummy
    for _ in range(n):
        fast = fast.next
    while fast.next:
        slow = slow.next
        fast = fast.next
    slow.next = slow.next.next
    return dummy.next
```

## 3. 與滑動視窗的比較

不定長滑動視窗也是同向雙指標，差別在**關心的是什麼**：

| | 滑動視窗 | 讀寫分離／快慢指標 |
|---|---|---|
| 關心 | 兩個指標**之間**的區間 | 指標**各自的位置**（寫入點、中點、環） |
| 典型輸出 | 最長、最短、個數 | 原地修改後的陣列、某個節點 |

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 原地修改陣列 | O(n) | O(1) |
| 中點、環偵測、環的入口 | O(n) | O(1) |

## 5. 常見錯誤

1. **讀寫分離時從前面覆寫還沒讀的資料**：合併類題目要從後面寫。
2. **比較對象寫錯**：去重要和「最後保留的數」`nums[slow − 1]` 比，不是和 `nums[fast − 1]` 比（後者在 80 題這類變形會錯）。
3. **快慢指標的迴圈條件**：要寫 `while fast and fast.next`，否則 `fast.next.next` 會出錯。
4. **刪除節點沒有用虛擬頭節點**：刪第一個節點時要額外判斷。
5. **以為快慢指標第一次相遇的地方就是環入口**：要再走一輪才是。

## 練習

- [26](https://leetcode.com/problems/remove-duplicates-from-sorted-array/)、[80](https://leetcode.com/problems/remove-duplicates-from-sorted-array-ii/)、[27](https://leetcode.com/problems/remove-element/)、[283](https://leetcode.com/problems/move-zeroes/)、[88](https://leetcode.com/problems/merge-sorted-array/)、[392](https://leetcode.com/problems/is-subsequence/)、[876](https://leetcode.com/problems/middle-of-the-linked-list/)、[141](https://leetcode.com/problems/linked-list-cycle/)、[142](https://leetcode.com/problems/linked-list-cycle-ii/)、[19](https://leetcode.com/problems/remove-nth-node-from-end-of-list/)（本篇例題）
- [287. Find the Duplicate Number](https://leetcode.com/problems/find-the-duplicate-number/)：把陣列看成鏈結串列，用 142 的方法
- [75. Sort Colors](https://leetcode.com/problems/sort-colors/)：三個指標的荷蘭國旗問題
- 技巧課程：[同向雙指標](/patterns/same-direction)、[鏈結串列指標](/patterns/list-pointer)

回到[本章總覽](/articles/03/00_introduction)複習四種類型的判斷方式。
