---
title: 11-3. 堆積與優先佇列
order: 3
description: 以陣列儲存完全二元樹，在 O(log n) 內插入與取出最小值；說明 heapq 與 priority_queue 的用法，並應用於會議室、合併 k 個串列與最接近原點的點
tags:
  - 堆積
  - 優先佇列
  - heapq
date: '2026-12-06'
draft: false
---

# 堆積與優先佇列

**堆積**是一棵完全二元樹，每個節點都**不大於**它的子節點（最小堆積）。所以**根就是最小值**。

| 操作 | 時間 |
|---|---|
| 看最小值 | O(1) |
| 放入一個數 | O(log n) |
| 取出最小值 | O(log n) |
| 把 n 個數建成堆積 | O(n) |

堆積**不支援**「找任意元素」或「取第 k 小」（除非逐一取出）。

## 1. 陣列表示法

完全二元樹可以緊密地存在陣列裡：索引 `i` 的子節點是 `2i + 1`、`2i + 2`，父節點是 `(i − 1) // 2`。

- **放入**：放到最後，然後**上浮**——比父節點小就交換，直到不比父節點小。
- **取出**：拿走根，把最後一個數搬到根，然後**下沉**——和**較小**的子節點交換，直到不比子節點大。

樹高是 `log n`，所以兩個操作都是 `O(log n)`。

<array-viz data-id="heap-array"></array-viz>

自己實作一次（實務上用內建的即可）：

```python
class MinHeap:
    def __init__(self):
        self.a = []

    def push(self, x):
        a = self.a
        a.append(x)
        i = len(a) - 1
        while i > 0 and a[(i - 1) // 2] > a[i]:          # 上浮
            p = (i - 1) // 2
            a[p], a[i] = a[i], a[p]
            i = p

    def pop(self):
        a = self.a
        top = a[0]
        last = a.pop()
        if a:
            a[0] = last
            i = 0
            while True:                                  # 下沉
                c = 2 * i + 1
                if c >= len(a):
                    break
                if c + 1 < len(a) and a[c + 1] < a[c]:
                    c += 1                               # 選較小的子節點
                if a[c] >= a[i]:
                    break
                a[c], a[i] = a[i], a[c]
                i = c
        return top

    def __len__(self):
        return len(self.a)
```

## 2. Python 的 heapq 與 C++ 的 priority_queue

```python
import heapq

h = []
heapq.heappush(h, 5)
heapq.heappush(h, 1)
smallest = h[0]              # 看最小值
heapq.heappop(h)             # 取出最小值
heapq.heapify(h)             # 把串列原地變成堆積，O(n)
heapq.nsmallest(3, [5, 1, 4, 2])   # 前 3 小
```

- `heapq` 只有**最小堆積**。要最大堆積，就存**負數**。
- 存元組時依序比較，例如 `(距離, 編號)`：距離相同時比編號。若元組包含無法比較的欄位（例如物件），加一個遞增的計數器當第二個元素。

```cpp
priority_queue<int> maxHeap;                                  // 預設是最大堆積
priority_queue<int, vector<int>, greater<int>> minHeap;       // 最小堆積
maxHeap.push(3); maxHeap.top(); maxHeap.pop();
```

## 3. 例題

### 例題 1：[1046. Last Stone Weight](https://leetcode.com/problems/last-stone-weight/)

每次拿最重的兩顆石頭相撞，重量相同就都消失，否則剩下差值。最後剩下的石頭多重（沒有就是 0）？反覆取最大值 → 最大堆積（存負數）。

```python
def last_stone_weight(stones):
    h = [-x for x in stones]
    heapq.heapify(h)
    while len(h) > 1:
        a = -heapq.heappop(h)
        b = -heapq.heappop(h)
        if a != b:
            heapq.heappush(h, -(a - b))
    return -h[0] if h else 0
```

### 例題 2：[253. Meeting Rooms II](https://leetcode.com/problems/meeting-rooms-ii/)（會員題）

給一些會議的 `[開始, 結束)`，最少需要幾間會議室？

依開始時間排序。最小堆積存「每間使用中的會議室**何時空出來**」。新會議開始時，如果最早空出的那間已經空了（結束時間 ≤ 開始時間），就沿用它；否則開一間新的。堆積的大小就是會議室數。

```python
def min_meeting_rooms(intervals):
    ends = []
    for start, end in sorted(intervals):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)     # 沿用最早空出的那間
        else:
            heapq.heappush(ends, end)        # 開新的
    return len(ends)
```

### 例題 3：[23. Merge k Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/)

合併 `k` 個排序好的鏈結串列。堆積裡放每個串列**目前的第一個節點**，每次取最小的接到結果後面，再把它的下一個節點放進堆積。總共 `O(N log k)`。

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def merge_k_lists(lists):
    h = [(node.val, i, node) for i, node in enumerate(lists) if node]
    heapq.heapify(h)                         # i 讓值相同時不會去比較節點物件
    dummy = tail = ListNode()
    while h:
        val, i, node = heapq.heappop(h)
        tail.next = node
        tail = node
        if node.next:
            heapq.heappush(h, (node.next.val, i, node.next))
    return dummy.next
```

### 例題 4：[973. K Closest Points to Origin](https://leetcode.com/problems/k-closest-points-to-origin/)

找離原點最近的 `k` 個點。維持一個大小 `k` 的**最大堆積**（依距離），超過 `k` 個就把最遠的捨棄，`O(n log k)`。

```python
def k_closest(points, k):
    h = []
    for x, y in points:
        heapq.heappush(h, (-(x * x + y * y), x, y))
        if len(h) > k:
            heapq.heappop(h)                 # 丟掉目前最遠的
    return [[x, y] for _, x, y in h]
```

更多「第 k 個」「前 k 個」「中位數」的題目在[第 4 章](/articles/04/03_kth_element)。

C++ 版本（會議室）：

```cpp
int minMeetingRooms(vector<vector<int>> intervals) {
    sort(intervals.begin(), intervals.end());
    priority_queue<int, vector<int>, greater<int>> ends;
    for (auto& it : intervals) {
        if (!ends.empty() && ends.top() <= it[0]) ends.pop();
        ends.push(it[1]);
    }
    return ends.size();
}
```

## 4. 常見錯誤

1. **以為 `h[1]` 是第二小**：堆積只保證根最小，其他位置沒有排序。
2. **最大堆積忘了把取出的值變回正數**。
3. **元組裡放不能比較的物件**：值相同時 Python 會去比較第二個元素而報錯；加一個編號。
4. **前 k 大用最大堆積存全部**：`O(n log n)`；應該用大小 `k` 的最小堆積。
5. **修改了堆積裡的元素卻沒有重新調整**：堆積的性質會被破壞；需要「修改」時，通常改用惰性刪除（放新的、舊的取出時再略過）。

## 練習

- [1046](https://leetcode.com/problems/last-stone-weight/)、[253](https://leetcode.com/problems/meeting-rooms-ii/)、[23](https://leetcode.com/problems/merge-k-sorted-lists/)、[973](https://leetcode.com/problems/k-closest-points-to-origin/)（本篇例題）
- [215](https://leetcode.com/problems/kth-largest-element-in-an-array/)、[295](https://leetcode.com/problems/find-median-from-data-stream/)：見[第 k 個元素](/articles/04/03_kth_element)
- [621. Task Scheduler](https://leetcode.com/problems/task-scheduler/)、[767. Reorganize String](https://leetcode.com/problems/reorganize-string/)：每次挑剩最多的
- 技巧課程：[Top K](/patterns/top-k)、[貪心＋堆積](/patterns/greedy-heap)、[掃描線＋堆積](/patterns/sweep-heap)

下一篇：[11-4 並查集的進階應用](/articles/11/04_union_find)。
