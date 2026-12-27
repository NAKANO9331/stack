---
title: 05-2. LRU 與 LFU 的完整實作
order: 2
description: 以自訂的雙向鏈結串列實作 O(1) 的 LRU 與 LFU，並延伸至具有到期時間的快取與 All O'one 資料結構
tags:
  - 設計題
  - LRU
  - LFU
  - 雙向鏈結串列
date: '2026-12-06'
draft: false
---

# LRU 與 LFU 的完整實作

[第 6 章](/articles/06/04_lru_lfu_design)介紹了 LRU、LFU 的概念，並用 Python 的 `OrderedDict` 寫出精簡版本。本篇**不使用任何內建的有序結構**，以雙向鏈結串列完整實作，並說明兩種變形。

## 1. 共用的雙向鏈結串列

用兩個哨兵節點，讓插入和刪除都不需要特殊判斷。

```python
class Node:
    __slots__ = ('key', 'val', 'freq', 'prev', 'next')

    def __init__(self, key=None, val=None):
        self.key, self.val, self.freq = key, val, 1
        self.prev = self.next = None


class DList:
    """雙向鏈結串列：前面最舊、後面最新。"""

    def __init__(self):
        self.head, self.tail = Node(), Node()
        self.head.next, self.tail.prev = self.tail, self.head
        self.size = 0

    def append(self, node):                  # 放到最後（最新）
        node.prev, node.next = self.tail.prev, self.tail
        self.tail.prev.next = node
        self.tail.prev = node
        self.size += 1

    def remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev
        self.size -= 1

    def pop_oldest(self):
        node = self.head.next
        self.remove(node)
        return node

    def __bool__(self):
        return self.size > 0
```

## 2. LRU

```python
class LRUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.map = {}
        self.order = DList()

    def get(self, key):
        node = self.map.get(key)
        if not node:
            return -1
        self.order.remove(node)
        self.order.append(node)                # 移到最新
        return node.val

    def put(self, key, value):
        if self.cap == 0:
            return
        node = self.map.get(key)
        if node:
            node.val = value
            self.order.remove(node)
            self.order.append(node)
            return
        if len(self.map) == self.cap:
            del self.map[self.order.pop_oldest().key]
        node = Node(key, value)
        self.map[key] = node
        self.order.append(node)
```

## 3. LFU

每個使用次數一條 `DList`，`min_freq` 記錄目前最小的次數。

```python
class LFUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.map = {}
        self.lists = {}                        # freq → DList
        self.min_freq = 0

    def _touch(self, node):
        f = node.freq
        lst = self.lists[f]
        lst.remove(node)
        if not lst:
            del self.lists[f]
            if self.min_freq == f:
                self.min_freq = f + 1
        node.freq = f + 1
        self.lists.setdefault(f + 1, DList()).append(node)

    def get(self, key):
        node = self.map.get(key)
        if not node:
            return -1
        self._touch(node)
        return node.val

    def put(self, key, value):
        if self.cap == 0:
            return
        node = self.map.get(key)
        if node:
            node.val = value
            self._touch(node)
            return
        if len(self.map) == self.cap:
            lst = self.lists[self.min_freq]
            old = lst.pop_oldest()
            if not lst:
                del self.lists[self.min_freq]
            del self.map[old.key]
        node = Node(key, value)
        self.map[key] = node
        self.lists.setdefault(1, DList()).append(node)
        self.min_freq = 1
```

C++ 版本（LFU，用 `std::list` 與迭代器）：

```cpp
class LFUCache {
    struct Item { int key, val, freq; };
    int cap, minFreq = 0;
    unordered_map<int, list<Item>> lists;                       // freq → 舊到新
    unordered_map<int, list<Item>::iterator> where;
    void touch(list<Item>::iterator it) {
        Item item = *it;
        lists[item.freq].erase(it);
        if (lists[item.freq].empty()) {
            lists.erase(item.freq);
            if (minFreq == item.freq) minFreq++;
        }
        item.freq++;
        lists[item.freq].push_back(item);
        where[item.key] = prev(lists[item.freq].end());
    }
public:
    LFUCache(int capacity) : cap(capacity) {}
    int get(int key) {
        auto f = where.find(key);
        if (f == where.end()) return -1;
        int v = f->second->val;
        touch(f->second);
        return v;
    }
    void put(int key, int value) {
        if (cap == 0) return;
        auto f = where.find(key);
        if (f != where.end()) {
            f->second->val = value;
            touch(f->second);
            return;
        }
        if ((int)where.size() == cap) {
            auto& lst = lists[minFreq];
            where.erase(lst.front().key);
            lst.pop_front();
            if (lst.empty()) lists.erase(minFreq);
        }
        lists[1].push_back({key, value, 1});
        where[key] = prev(lists[1].end());
        minFreq = 1;
    }
};
```

## 4. 變形一：具有到期時間的 LRU

`put(key, value, ttl, now)`：這筆資料在時間 `now + ttl` 之後就失效；`get(key, now)` 時如果已經過期，視為不存在（並刪除）。容量滿時，**先清掉已過期的**，還是滿的話再淘汰最久沒用的。

```python
class TTLCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.map = {}
        self.order = DList()

    def _expired(self, node, now):
        return node.freq <= now                # 這裡借用 freq 欄位存「到期時間」

    def get(self, key, now):
        node = self.map.get(key)
        if not node:
            return -1
        if self._expired(node, now):
            self.order.remove(node)
            del self.map[key]
            return -1
        self.order.remove(node)
        self.order.append(node)
        return node.val

    def put(self, key, value, ttl, now):
        if key in self.map:
            self.order.remove(self.map.pop(key))
        if len(self.map) >= self.cap:
            for k in [k for k, nd in self.map.items() if self._expired(nd, now)]:
                self.order.remove(self.map.pop(k))     # 先清掉已過期的
        if self.cap == 0:
            return
        if len(self.map) >= self.cap:
            del self.map[self.order.pop_oldest().key]
        node = Node(key, value)
        node.freq = now + ttl
        self.map[key] = node
        self.order.append(node)
```

（清除過期資料時掃過整張表是 O(n)。如果過期很常發生，可以另外用一個「依到期時間排序的堆積」，用惰性刪除把清除變成均攤 O(log n)。）

## 5. 變形二：[432. All O'one Data Structure](https://leetcode.com/problems/all-oone-data-structure/)

支援 `inc(key)`、`dec(key)`（計數變 0 就刪除），以及 O(1) 的 `getMaxKey`、`getMinKey`。

和 LFU 一樣「依計數分組」：一條**依計數排序的桶子串列**，每個桶子存「計數為 c 的所有 key」。`inc` 時把 key 移到下一個桶子（計數 c + 1，不存在就在後面新建），`dec` 反之。最大、最小就是串列的頭尾。

```python
class Bucket:
    __slots__ = ('count', 'keys', 'prev', 'next')

    def __init__(self, count):
        self.count, self.keys = count, set()
        self.prev = self.next = None


class AllOne:
    def __init__(self):
        self.head, self.tail = Bucket(0), Bucket(float('inf'))
        self.head.next, self.tail.prev = self.tail, self.head
        self.where = {}                        # key → 所在的桶子

    def _insert_after(self, b, count):
        nb = Bucket(count)
        nb.prev, nb.next = b, b.next
        b.next.prev = nb
        b.next = nb
        return nb

    def _remove_if_empty(self, b):
        if not b.keys and b is not self.head:
            b.prev.next, b.next.prev = b.next, b.prev

    def inc(self, key):
        b = self.where.get(key, self.head)
        nb = b.next if b.next.count == b.count + 1 else self._insert_after(b, b.count + 1)
        nb.keys.add(key)
        self.where[key] = nb
        if b is not self.head:
            b.keys.discard(key)
            self._remove_if_empty(b)

    def dec(self, key):
        b = self.where[key]
        b.keys.discard(key)
        if b.count == 1:
            del self.where[key]
        else:
            pb = b.prev if b.prev.count == b.count - 1 else self._insert_after(b.prev, b.count - 1)
            pb.keys.add(key)
            self.where[key] = pb
        self._remove_if_empty(b)

    def get_max_key(self):
        return next(iter(self.tail.prev.keys)) if self.tail.prev is not self.head else ''

    def get_min_key(self):
        return next(iter(self.head.next.keys)) if self.head.next is not self.tail else ''
```

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| LRU、LFU 的 `get`、`put` | O(1) | O(容量) |
| 具到期時間的 `get` | O(1) | O(容量) |
| 具到期時間的 `put` | O(1)，清除過期資料時 O(容量) | O(容量) |
| All O'one 的所有操作 | O(1) | O(鍵的數量) |

## 7. 常見錯誤

1. **節點沒有存 key**：淘汰時無法從雜湊表刪除。
2. **LFU 新增 key 時忘了把 `min_freq` 設成 1**。
3. **TTL 快取過期的資料還佔著容量**：要先清除過期的再決定淘汰誰。
4. **All O'one 的桶子空了沒有移除**：最大、最小會回傳空的桶子。
5. **C++ 用迭代器時，容器的元素被刪除後還在用舊的迭代器**。

## 練習

- [146](https://leetcode.com/problems/lru-cache/)、[460](https://leetcode.com/problems/lfu-cache/)、[432](https://leetcode.com/problems/all-oone-data-structure/)（本篇例題）
- [1797. Design Authentication Manager](https://leetcode.com/problems/design-authentication-manager/)：帶過期時間的設計題

下一篇：[05-3 跳躍表](/articles/05/03_skip_list)。
