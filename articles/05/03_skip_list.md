---
title: 05-3. 跳躍表：用擲硬幣維持平衡
order: 3
description: 在排序鏈結串列上加幾層「快速道路」，每個節點以 1/2 的機率往上長一層，就能期望 O(log n) 地搜尋、插入、刪除；完整實作並分析為什麼期望高度是 log n
tags:
  - 跳躍表
  - 鏈結串列
  - 隨機化
  - 有序集合
date: '2026-12-06'
draft: false
---

# 跳躍表：用擲硬幣維持平衡

排序陣列搜尋快（二分 O(log n)）但插入慢（O(n)）；排序鏈結串列插入快（找到位置後 O(1)）但搜尋慢（O(n)）。平衡樹兩者都 O(log n)，但旋轉的程式很複雜。

**跳躍表**（skip list）用一個簡單得多的方法達到期望 O(log n)：

> 在排序鏈結串列上面，再蓋幾層「快速道路」。第 1 層有大約一半的節點，第 2 層大約四分之一……搜尋時從最高層開始，能往前跳就跳，跳過頭了就往下一層。

```
第 3 層: head ───────────────────────────► 50 ────────────► None
第 2 層: head ──────────► 20 ────────────► 50 ──► 70 ─────► None
第 1 層: head ──► 10 ──► 20 ──► 30 ──► 40 ► 50 ──► 70 ──► 80 ► None
```

**每個節點要長到第幾層，用擲硬幣決定**：先放在第 1 層，然後每擲出一次正面就多長一層。不需要任何旋轉或重新平衡。

## 1. 實作

### 例題：[1206. Design Skiplist](https://leetcode.com/problems/design-skiplist/)

支援 `search(target)`、`add(num)`、`erase(num)`（可能有重複的數）。

```python
import random


class SkipNode:
    __slots__ = ('val', 'next')

    def __init__(self, val, level):
        self.val = val
        self.next = [None] * level             # next[i]：第 i 層的下一個節點


class Skiplist:
    MAX_LEVEL = 32
    P = 0.5

    def __init__(self, seed=None):
        self.head = SkipNode(float('-inf'), self.MAX_LEVEL)
        self.level = 1                         # 目前用到的層數
        self.rng = random.Random(seed)

    def _random_level(self):
        lv = 1
        while lv < self.MAX_LEVEL and self.rng.random() < self.P:
            lv += 1
        return lv

    def _find_prev(self, target):
        """回傳每一層中「最後一個 < target」的節點。"""
        update = [self.head] * self.MAX_LEVEL
        node = self.head
        for i in range(self.level - 1, -1, -1):        # 從最高層往下
            while node.next[i] and node.next[i].val < target:
                node = node.next[i]                    # 能往前就往前
            update[i] = node
        return update

    def search(self, target):
        nxt = self._find_prev(target)[0].next[0]
        return nxt is not None and nxt.val == target

    def add(self, num):
        update = self._find_prev(num)
        lv = self._random_level()
        if lv > self.level:
            for i in range(self.level, lv):
                update[i] = self.head                  # 新的高層：前一個就是 head
            self.level = lv
        node = SkipNode(num, lv)
        for i in range(lv):                            # 每一層都像鏈結串列一樣插入
            node.next[i] = update[i].next[i]
            update[i].next[i] = node

    def erase(self, num):
        update = self._find_prev(num)
        node = update[0].next[0]
        if node is None or node.val != num:
            return False
        for i in range(len(node.next)):
            if update[i].next[i] is node:
                update[i].next[i] = node.next[i]
        while self.level > 1 and self.head.next[self.level - 1] is None:
            self.level -= 1                            # 最高層空了就降下來
        return True

    def to_list(self):
        out, node = [], self.head.next[0]
        while node:
            out.append(node.val)
            node = node.next[0]
        return out
```

關鍵是 `_find_prev`：記下**每一層**停下來的位置 `update[i]`，插入和刪除時，每一層都只是普通的鏈結串列操作（在 `update[i]` 後面接上或拿掉）。

C++ 版本：

```cpp
class Skiplist {
    static const int MAXL = 32;
    struct Node {
        int val;
        vector<Node*> next;
        Node(int v, int lv) : val(v), next(lv, nullptr) {}
    };
    Node* head = new Node(INT_MIN, MAXL);
    int level = 1;
    mt19937 rng{12345};
    int randomLevel() {
        int lv = 1;
        while (lv < MAXL && (rng() & 1)) lv++;
        return lv;
    }
    vector<Node*> findPrev(int target) {
        vector<Node*> update(MAXL, head);
        Node* node = head;
        for (int i = level - 1; i >= 0; i--) {
            while (node->next[i] && node->next[i]->val < target) node = node->next[i];
            update[i] = node;
        }
        return update;
    }
public:
    bool search(int target) {
        Node* n = findPrev(target)[0]->next[0];
        return n && n->val == target;
    }
    void add(int num) {
        auto update = findPrev(num);
        int lv = randomLevel();
        if (lv > level) level = lv;                   // update 的高層本來就是 head
        Node* node = new Node(num, lv);
        for (int i = 0; i < lv; i++) {
            node->next[i] = update[i]->next[i];
            update[i]->next[i] = node;
        }
    }
    bool erase(int num) {
        auto update = findPrev(num);
        Node* node = update[0]->next[0];
        if (!node || node->val != num) return false;
        for (int i = 0; i < (int)node->next.size(); i++)
            if (update[i]->next[i] == node) update[i]->next[i] = node->next[i];
        delete node;
        while (level > 1 && !head->next[level - 1]) level--;
        return true;
    }
};
```

## 2. 為什麼期望是 O(log n)

- **層數**：一個節點長到第 `k` 層的機率是 `(1/2)^(k−1)`。n 個節點中，最高層大約是 `log₂ n`（第 `log₂ n + c` 層以上還有節點的機率不超過 `2^(−c)`）。
- **每一層走幾步**：**倒著看**搜尋的路徑——從目標往回走，每一步「往左」或「往上」。一個節點有 1/2 的機率會長到上一層，所以平均走 2 步就會往上一層。總步數期望 ≈ 2 × 層數 = `O(log n)`。
- **空間**：每個節點平均有 `1 + 1/2 + 1/4 + … = 2` 個指標，總空間 `O(n)`。

「期望」的意思是：不管輸入是什麼，平均起來都是 O(log n)；只有在擲硬幣**運氣極差**時才會變慢，而且機率隨 n 增加急速下降。這和快速排序的隨機 pivot 是同一種想法。

## 3. 跳躍表 vs 平衡樹

| | 跳躍表 | 紅黑樹／AVL |
|---|---|---|
| 搜尋、插入、刪除 | 期望 O(log n) | 最壞 O(log n) |
| 實作難度 | **簡單**（就是多層鏈結串列） | 困難（旋轉、顏色） |
| 依序走訪、範圍查詢 | 很自然（第 1 層就是排序串列） | 需要中序走訪 |
| 並行處理 | 容易做成無鎖版本 | 困難 |

Redis 的有序集合（sorted set）就是用跳躍表實作的。

## 4. 常見錯誤

1. **搜尋只在第 1 層走**：失去跳躍表的意義，變成 O(n)。
2. **插入時新的高層沒有把前一個節點設成 head**。
3. **刪除時只拿掉第 1 層**：高層的指標還指著被刪除的節點。
4. **層數上限太小**：節點多時大量節點擠在最高層，退化。
5. **用固定的規律決定層數**（例如每兩個升一層）：插入刪除後就不平衡了，必須隨機。

## 練習

- [1206. Design Skiplist](https://leetcode.com/problems/design-skiplist/)（本篇例題）
- 用跳躍表實作「第一個 ≥ x 的元素」：就是 `_find_prev(x)[0].next[0]`
- 比較：用排序陣列＋`bisect` 實作同樣的介面，觀察插入的成本

下一篇：[05-4 二元樹](/articles/05/04_binary_tree)。
