---
title: 01-7. 堆積與堆積排序
order: 7
description: 堆積的上浮與下沉、O(n) 建立堆積及其證明、自訂優先順序，以及原地的堆積排序
tags:
  - 堆積
  - 優先佇列
  - 堆積排序
  - 基礎
date: '2026-12-06'
draft: false
---

# 堆積與堆積排序

**優先佇列**：每次取出**優先順序最高**的元素，與放入的先後無關。**堆積**是實作優先佇列最常用的結構。

堆積的陣列表示、上浮與下沉的逐步演示，以及會議室、合併 k 個串列等應用見[第 11 章](/articles/11/03_heap_intro)。本篇說明三個主題：**O(n) 建立堆積**、**自訂優先順序**、**堆積排序**。

## 1. 下沉操作與 O(n) 建立堆積

把一個任意陣列變成堆積，最直接的做法是逐一 `push`，`O(n log n)`。更好的做法：**從最後一個非葉節點開始，往前對每個節點做下沉**。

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

**O(n) 的證明**：下沉的成本是節點的**高度**。一棵 n 個節點的完全二元樹，大約一半的節點是葉節點（高度 0），四分之一高度 1，八分之一高度 2……總成本：

```
n/4 · 1 + n/8 · 2 + n/16 · 3 + … = n · Σ k / 2^(k+1) ≤ n
```

所以是 `O(n)`。Python 的 `heapq.heapify` 就是這樣做的。

## 2. 自訂優先順序

`heapq` 只有最小堆積，而且直接比較元素。常見的三種寫法：

- **最大堆積**：存負數 `-x`。
- **依某個鍵**：存 `(鍵, 元素)` 元組。
- **鍵相同時元素不能比較**（例如物件）：存 `(鍵, 遞增編號, 元素)`。

也可以寫一個接受比較函式的堆積：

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

C++ 的 `priority_queue` 預設是**最大堆積**；第三個模板參數是比較函式，**回傳 true 代表左邊的優先順序比較低**：

```cpp
struct Task { int priority; string name; };
struct ByPriority {
    bool operator()(const Task& a, const Task& b) const { return a.priority > b.priority; }   // priority 小的先出
};
priority_queue<Task, vector<Task>, ByPriority> pq;
```

## 3. 堆積排序

1. 把陣列建成**最大堆積**（O(n)）。
2. 反覆把堆積頂端（最大值）和堆積的最後一個元素交換，堆積的大小減 1，再對新的堆積頂端下沉。

最大值逐一被放到陣列的尾端，最後陣列由小到大排好。原地、`O(n log n)`、不穩定。

```python
def heap_sort(a):
    a = list(a)
    greater = lambda x, y: x > y
    heapify(a, greater)                          # 最大堆積
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]              # 最大值放到最後
        sift_down(a, 0, end, greater)            # 剩下的 a[0:end] 恢復成堆積
    return a
```

C++ 版本：

```cpp
void siftDown(vector<int>& a, int i, int n) {        // 最大堆積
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

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 查看最小值 | O(1) | O(1) |
| 插入、取出 | O(log n) | O(1) |
| 建立堆積 | O(n) | O(1) |
| 堆積排序 | O(n log n) | O(1) |

## 5. 常見錯誤

1. **建立堆積時從索引 0 往後做下沉**：要從最後一個非葉節點**往前**做，子樹才會先變成堆積。
2. **下沉時和「任一個」子節點比較**：要和**較小**（最小堆積）的那個子節點交換。
3. **C++ 比較函式的方向顛倒**：`priority_queue` 會把「比較結果為 true 的左邊」排在後面。
4. **堆積排序後忘了縮小堆積的範圍**：已經放到尾端的最大值又被下沉換回來。

## 練習

- [912. Sort an Array](https://leetcode.com/problems/sort-an-array/)：用堆積排序實作
- [1046. Last Stone Weight](https://leetcode.com/problems/last-stone-weight/)：最大堆積
- [215. Kth Largest Element in an Array](https://leetcode.com/problems/kth-largest-element-in-an-array/)：見[第 k 個元素](/articles/04/03_kth_element)
- 技巧課程：[Top K](/patterns/top-k)

下一篇：[01-8 樹與二元搜尋樹](/articles/01/08_tree)。
