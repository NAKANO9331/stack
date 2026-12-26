---
title: 01-7. 堆與優先佇列：上浮、下沉與堆排序
order: 7
description: 完全二元樹存進陣列、父節點不大於子節點；實作上浮與下沉、O(n) 建堆並證明它，支援自訂優先順序，最後用堆做原地的堆排序
tags:
  - 堆
  - 優先佇列
  - 堆排序
  - 基礎
date: '2026-12-06'
draft: false
---

# 堆與優先佇列：上浮、下沉與堆排序

**優先佇列**：每次取出的是「**優先順序最高**」的元素，而不是最早放進來的。**堆**是實作優先佇列最常用的結構。

堆的陣列表示、上浮下沉的逐步演示，以及解題應用（會議室、合併 k 個串列……）在[第 11 章的堆](/articles/11/03_heap_intro)。這一篇補充三件事：**O(n) 建堆**、**自訂優先順序**、**堆排序**。

## 1. 下沉與 O(n) 建堆

把一個任意陣列變成堆，最直接的做法是一個一個 `push`，`O(n log n)`。更好的做法：**從最後一個非葉節點開始，往前對每個節點做下沉**。

```python
def sift_down(a, i, n, less):
    """把 a[i] 往下沉，直到它不比子節點「差」。只看 a[0:n]。"""
    while True:
        best = i
        for c in (2 * i + 1, 2 * i + 2):
            if c < n and less(a[c], a[best]):
                best = c
        if best == i:
            return
        a[i], a[best] = a[best], a[i]
        i = best


def heapify(a, less=lambda x, y: x < y):
    for i in range(len(a) // 2 - 1, -1, -1):     # 葉節點不用處理
        sift_down(a, i, len(a), less)
```

**為什麼是 O(n)？** 下沉的成本是節點的**高度**。一棵 n 個節點的完全二元樹，大約一半的節點是葉子（高度 0），四分之一高度 1，八分之一高度 2……總成本：

```
n/4 · 1 + n/8 · 2 + n/16 · 3 + … = n · Σ k / 2^(k+1) ≤ n
```

所以是 `O(n)`。Python 的 `heapq.heapify` 就是這樣做的。

## 2. 自訂優先順序

`heapq` 只有最小堆，而且直接比較元素。常見的三種寫法：

- **最大堆**：存負數 `-x`。
- **依某個鍵**：存 `(鍵, 元素)` 元組。
- **鍵相同時元素不能比較**（例如物件）：存 `(鍵, 遞增編號, 元素)`。

也可以寫一個接受比較函式的堆：

```python
class Heap:
    def __init__(self, less=lambda x, y: x < y):
        self.a = []
        self.less = less

    def push(self, x):
        a, less = self.a, self.less
        a.append(x)
        i = len(a) - 1
        while i > 0 and less(a[i], a[(i - 1) // 2]):     # 上浮
            p = (i - 1) // 2
            a[i], a[p] = a[p], a[i]
            i = p

    def pop(self):
        a = self.a
        a[0], a[-1] = a[-1], a[0]
        top = a.pop()
        sift_down(a, 0, len(a), self.less)
        return top

    def peek(self):
        return self.a[0]

    def __len__(self):
        return len(self.a)
```

C++ 的 `priority_queue` 預設是**最大堆**；第三個模板參數是比較函式，**回傳 true 代表左邊的優先順序比較低**：

```cpp
struct Task { int priority; string name; };
struct ByPriority {
    bool operator()(const Task& a, const Task& b) const { return a.priority > b.priority; }   // priority 小的先出
};
priority_queue<Task, vector<Task>, ByPriority> pq;
```

## 3. 堆排序

1. 把陣列建成**最大堆**（O(n)）。
2. 反覆把堆頂（最大值）和堆的最後一個元素交換，堆的大小減 1，再對新的堆頂下沉。

最大值一個一個被放到陣列的尾端，最後陣列由小到大排好。原地、`O(n log n)`、不穩定。

```python
def heap_sort(a):
    a = list(a)
    greater = lambda x, y: x > y
    heapify(a, greater)                          # 最大堆
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]              # 最大值放到最後
        sift_down(a, 0, end, greater)            # 剩下的 a[0:end] 恢復成堆
    return a
```

C++ 版本：

```cpp
void siftDown(vector<int>& a, int i, int n) {        // 最大堆
    while (true) {
        int best = i;
        for (int c : {2 * i + 1, 2 * i + 2})
            if (c < n && a[c] > a[best]) best = c;
        if (best == i) return;
        swap(a[i], a[best]);
        i = best;
    }
}

void heapSort(vector<int>& a) {
    int n = a.size();
    for (int i = n / 2 - 1; i >= 0; i--) siftDown(a, i, n);
    for (int end = n - 1; end > 0; end--) {
        swap(a[0], a[end]);
        siftDown(a, 0, end);
    }
}
```

## 4. 常見錯誤

1. **建堆時從索引 0 往後做下沉**：要從最後一個非葉節點**往前**做，子樹才會先變成堆。
2. **下沉時和「任一個」子節點比較**：要和**較小**（最小堆）的那個子節點交換。
3. **C++ 比較函式的方向搞反**：`priority_queue` 會把「比較結果為 true 的左邊」排在後面。
4. **堆排序後忘了縮小堆的範圍**：已經放到尾端的最大值又被下沉換回來。

## 練習

- [912. Sort an Array](https://leetcode.com/problems/sort-an-array/)：用堆排序實作
- [1046. Last Stone Weight](https://leetcode.com/problems/last-stone-weight/)：最大堆
- [215. Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/)：見[第 k 個元素](/articles/04/03_kth_element)
- 技巧課程：[Top K](/patterns/top-k)

下一篇：[01-8 樹](/articles/01/08_tree)。
