---
title: 06-4. LRU 與 LFU 快取設計
order: 4
description: 以雜湊表定位節點、以雙向鏈結串列維護順序，在 O(1) 內完成查詢、更新與淘汰，並推廣至依使用次數淘汰的 LFU
tags:
  - 設計題
  - LRU
  - LFU
  - 雙向鏈結串列
  - 雜湊表
date: '2026-12-06'
draft: false
---

# LRU 與 LFU 快取設計

快取的容量有限，容量已滿時必須淘汰既有資料。常見的淘汰策略有兩種：

- **LRU（Least Recently Used）**：淘汰**最久沒被使用**的。
- **LFU（Least Frequently Used）**：淘汰**使用次數最少**的；次數一樣時，淘汰其中最久沒用的。

題目通常要求 `get` 和 `put` 都是 **O(1)**。

## 1. LRU 的操作需求

- 用 `key` 找到資料 → **雜湊表**，O(1)。
- 維護「使用時間的先後」，而且要能：把任一個項目移到「最新」、移除「最舊」→ **雙向鏈結串列**，O(1)（前提是已經拿到節點本身，而雜湊表恰好存的就是節點）。

所以 LRU = 雜湊表（key → 節點）＋ 雙向鏈結串列（依使用時間排序）。

```
最舊                                       最新
head ⇄ [k=3] ⇄ [k=1] ⇄ [k=7] ⇄ tail
```

### 例題 1：[146. LRU Cache](https://leetcode.com/problems/lru-cache/)

```python
class _Node:
    __slots__ = ('key', 'val', 'prev', 'next')

    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.map = {}                          # key → 節點
        self.head, self.tail = _Node(), _Node()   # 兩個哨兵，省掉邊界判斷
        self.head.next, self.tail.prev = self.tail, self.head

    def _remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _add_newest(self, node):               # 放到 tail 前面（最新）
        node.prev, node.next = self.tail.prev, self.tail
        self.tail.prev.next = node
        self.tail.prev = node

    def get(self, key):
        node = self.map.get(key)
        if node is None:
            return -1
        self._remove(node)                     # 用過了，移到最新
        self._add_newest(node)
        return node.val

    def put(self, key, value):
        node = self.map.get(key)
        if node:
            node.val = value
            self._remove(node)
            self._add_newest(node)
            return
        if len(self.map) == self.cap:
            oldest = self.head.next            # 淘汰最舊的
            self._remove(oldest)
            del self.map[oldest.key]           # 節點要存 key，才能從雜湊表刪除
        node = _Node(key, value)
        self.map[key] = node
        self._add_newest(node)
```

Python 的 `collections.OrderedDict` 內部就是「雜湊表＋雙向鏈結串列」，可以直接用：

```python
from collections import OrderedDict


class LRUCacheOrdered:
    def __init__(self, capacity):
        self.cap = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            return -1
        self.data.move_to_end(key)             # 移到最新
        return self.data[key]

    def put(self, key, value):
        if key in self.data:
            self.data.move_to_end(key)
        self.data[key] = value
        if len(self.data) > self.cap:
            self.data.popitem(last=False)      # 移除最舊
```

面試時可以先寫 `OrderedDict` 版本，再說明它背後的結構；如果要求「不能用內建」，就寫第一個版本。

C++ 版本（`std::list` 是雙向鏈結串列，`splice` 可以 O(1) 移動節點）：

```cpp
class LRUCache {
    int cap;
    list<pair<int, int>> items;                              // 前面最新，後面最舊
    unordered_map<int, list<pair<int, int>>::iterator> pos;
public:
    LRUCache(int capacity) : cap(capacity) {}
    int get(int key) {
        auto it = pos.find(key);
        if (it == pos.end()) return -1;
        items.splice(items.begin(), items, it->second);    // 移到最前面
        return it->second->second;
    }
    void put(int key, int value) {
        auto it = pos.find(key);
        if (it != pos.end()) {
            it->second->second = value;
            items.splice(items.begin(), items, it->second);
            return;
        }
        if ((int)items.size() == cap) {
            pos.erase(items.back().first);
            items.pop_back();
        }
        items.emplace_front(key, value);
        pos[key] = items.begin();
    }
};
```

## 2. LFU：依使用次數分組

LFU 要淘汰「次數最少、其中最久沒用」的項目。做法：

- `key_info`：`key → (value, freq)`。
- `groups`：`freq → OrderedDict`（同一個次數的 key，依使用時間排序；本身就是一個小型 LRU）。
- `min_freq`：目前最小的次數。

操作：

- **使用一個 key**（get 或更新）：從 `groups[freq]` 移到 `groups[freq + 1]` 的最新位置。如果 `groups[freq]` 空了而且 `freq == min_freq`，`min_freq += 1`。
- **新增 key**：滿了就從 `groups[min_freq]` 移除最舊的；新項目次數是 1，`min_freq = 1`。

每個操作都是 O(1)。

### 例題 2：[460. LFU Cache](https://leetcode.com/problems/lfu-cache/)

```python
from collections import defaultdict


class LFUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.key_info = {}                     # key → [value, freq]
        self.groups = defaultdict(OrderedDict)  # freq → OrderedDict(key → None)，舊 → 新
        self.min_freq = 0

    def _touch(self, key):
        """把 key 的次數加 1，並移到新次數那一組的最新位置。"""
        info = self.key_info[key]
        f = info[1]
        del self.groups[f][key]
        if not self.groups[f]:
            del self.groups[f]
            if self.min_freq == f:
                self.min_freq = f + 1
        info[1] = f + 1
        self.groups[f + 1][key] = None

    def get(self, key):
        if key not in self.key_info:
            return -1
        self._touch(key)
        return self.key_info[key][0]

    def put(self, key, value):
        if self.cap == 0:
            return
        if key in self.key_info:
            self.key_info[key][0] = value
            self._touch(key)
            return
        if len(self.key_info) == self.cap:
            old, _ = self.groups[self.min_freq].popitem(last=False)   # 次數最少中最舊的
            if not self.groups[self.min_freq]:
                del self.groups[self.min_freq]
            del self.key_info[old]
        self.key_info[key] = [value, 1]
        self.groups[1][key] = None
        self.min_freq = 1
```

為什麼 `min_freq` 只需要這樣維護？`min_freq` 只會在兩種情況改變：(1) 最小次數那一組的最後一個 key 被使用，次數 +1，新的最小值恰好是 `f + 1`；(2) 加入新 key，最小值變成 1。淘汰時不需要重新找最小值，因為淘汰之後馬上會加入一個次數 1 的新 key。

## 3. LRU 與 LFU 的比較

| | LRU | LFU |
|---|---|---|
| 淘汰誰 | 最久沒用的 | 用得最少的（平手時最久沒用的） |
| 結構 | 雜湊表＋一條雙向鏈結串列 | 雜湊表＋「每個次數一條」雙向鏈結串列＋`min_freq` |
| 優點 | 簡單，適合「最近用過的很可能再用」 | 能保留長期熱門的資料 |
| 缺點 | 一次大量掃描會把熱門資料擠掉 | 早期熱門、後來不再用的資料很難被淘汰 |

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| LRU 的 `get`、`put` | O(1) | O(容量) |
| LFU 的 `get`、`put` | O(1) | O(容量) |

## 5. 常見錯誤

1. **節點沒存 key**：淘汰時拿到節點，卻無法從雜湊表刪除。
2. **`put` 已存在的 key 時忘了更新使用時間**：它也算一次「使用」。
3. **LFU 的 `put` 已存在的 key 沒有增加次數**：題目規定更新也算使用。
4. **容量為 0**：LFU 題目會測，`put` 要直接忽略。
5. **LFU 淘汰時用錯組**：要從 `groups[min_freq]` 淘汰最舊的，而不是整體最舊的。

## 練習

- [146](https://leetcode.com/problems/lru-cache/)、[460](https://leetcode.com/problems/lfu-cache/)（本篇例題）
- [432. All O'one Data Structure](https://leetcode.com/problems/all-oone-data-structure/)：同樣是「依次數分組的雙向鏈結串列」
- [588. Design In-Memory File System](https://leetcode.com/problems/design-in-memory-file-system/)：另一種常見的設計題

下一篇：[06-5 堆疊與佇列的設計題](/articles/06/05_design_problems)。
