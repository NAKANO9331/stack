---
title: 01-4. 雜湊表的原理與實作
order: 4
description: 雜湊函數將鍵映射到陣列索引；說明分離鏈結與開放定址兩種碰撞處理、負載因子與擴容，並整理解題中的四種典型用途
tags:
  - 雜湊表
  - HashMap
  - 雜湊函數
  - 基礎
date: '2026-12-06'
draft: false
---

# 雜湊表的原理與實作

雜湊表（hash table，Python 的 `dict`／`set`、C++ 的 `unordered_map`／`unordered_set`）讓「用 key 找 value」平均只要 **O(1)**。

## 1. 基本原理

陣列可以用索引 O(1) 取值，但 key 不一定是小整數（可能是字串、很大的數）。**雜湊函數**把任意 key 轉成一個整數，再對陣列長度取餘數，就得到一個索引：

```
index = hash(key) % 桶子數
```

好的雜湊函數會讓 key **平均分散**到各個桶子。

## 2. 碰撞處理

不同的 key 可能算出同一個索引，這叫**碰撞**，必定會發生（key 的可能值遠多於桶子數）。兩種處理方式：

- **分離鏈結**（separate chaining）：每個桶子存一個串列，碰撞的 key 都放進同一個串列。
- **開放定址**（open addressing）：桶子被佔用時，依某個規則（例如往下一格）找下一個空位。

<array-viz data-id="hash-chaining"></array-viz>

## 3. 負載因子與擴容

**負載因子** = 元素數 / 桶子數。負載因子越高，鏈越長、查詢越慢。所以當負載因子超過門檻（例如 0.75），就把桶子數**加倍**，所有元素重新計算位置（rehash）。和[動態陣列](/articles/01/03_dynamic_array)一樣，加倍讓擴容的成本均攤後是 O(1)。

只要雜湊函數分散得夠好、負載因子保持在常數以下，每個桶子的平均長度就是常數，查詢**平均 O(1)**。最壞情況（全部碰撞在同一桶）是 O(n)。

## 4. 實作

分離鏈結版本：

```python
class HashMap:
    def __init__(self, capacity=8, max_load=0.75):
        self._buckets = [[] for _ in range(capacity)]
        self._size = 0
        self._max_load = max_load

    def _index(self, key):
        return hash(key) % len(self._buckets)

    def put(self, key, value):
        bucket = self._buckets[self._index(key)]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value              # 已經存在：更新
                return
        bucket.append([key, value])
        self._size += 1
        if self._size / len(self._buckets) > self._max_load:
            self._rehash(2 * len(self._buckets))

    def get(self, key, default=None):
        for k, v in self._buckets[self._index(key)]:
            if k == key:
                return v
        return default

    def remove(self, key):
        bucket = self._buckets[self._index(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self._size -= 1
                return True
        return False

    def _rehash(self, new_capacity):
        old = self._buckets
        self._buckets = [[] for _ in range(new_capacity)]
        for bucket in old:
            for k, v in bucket:
                self._buckets[self._index(k)].append([k, v])   # 桶子數變了，位置要重算

    def __len__(self):
        return self._size

    def bucket_count(self):
        return len(self._buckets)
```

開放定址（線性探測）版本的要點：刪除時不能直接清空格子（會切斷後面 key 的探測路徑），要放一個「**已刪除**」的墓碑標記。

```python
class LinearProbingSet:
    _EMPTY, _DELETED = object(), object()

    def __init__(self, capacity=8):
        self._slots = [self._EMPTY] * capacity
        self._size = 0

    def _probe(self, key):
        """依序產生 key 的探測位置。"""
        n = len(self._slots)
        i = hash(key) % n
        for _ in range(n):
            yield i
            i = (i + 1) % n

    def contains(self, key):
        for i in self._probe(key):
            s = self._slots[i]
            if s is self._EMPTY:
                return False                 # 遇到從沒用過的格子，代表不存在
            if s is not self._DELETED and s == key:
                return True
        return False

    def add(self, key):
        if self.contains(key):
            return
        if (self._size + 1) * 2 > len(self._slots):      # 負載因子保持在 0.5 以下
            old = [s for s in self._slots if s is not self._EMPTY and s is not self._DELETED]
            self._slots = [self._EMPTY] * (2 * len(self._slots))
            self._size = 0
            for k in old:
                self.add(k)
        for i in self._probe(key):
            if self._slots[i] is self._EMPTY or self._slots[i] is self._DELETED:
                self._slots[i] = key
                self._size += 1
                return

    def remove(self, key):
        for i in self._probe(key):
            s = self._slots[i]
            if s is self._EMPTY:
                return
            if s is not self._DELETED and s == key:
                self._slots[i] = self._DELETED   # 墓碑，不能直接設成空
                self._size -= 1
                return
```

## 5. 典型用途

1. **判斷看過沒**：`set`。例如[兩數之和](https://leetcode.com/problems/two-sum/)。
2. **計數**：`collections.Counter`。例如字母異位詞。
3. **分組**：key 是「組的特徵」，value 是該組的所有元素。
4. **記住位置**：value 是索引，例如「第一次出現的位置」。

### 例題：[49. Group Anagrams](https://leetcode.com/problems/group-anagrams/)

把字母組成相同的字串分在同一組。**排序後的字串**就是組的特徵，當成 key。

```python
from collections import defaultdict


def group_anagrams(strs):
    groups = defaultdict(list)
    for s in strs:
        groups[''.join(sorted(s))].append(s)
    return list(groups.values())
```

C++ 的 key 必須能雜湊；`unordered_map` 不能直接用 `vector` 或 `pair` 當 key（要自己提供雜湊函數），可以改用 `map`（有序，O(log n)）或把它轉成字串。

```cpp
vector<vector<string>> groupAnagrams(const vector<string>& strs) {
    unordered_map<string, vector<string>> groups;
    for (const string& s : strs) {
        string key = s;
        sort(key.begin(), key.end());
        groups[key].push_back(s);
    }
    vector<vector<string>> out;
    for (auto& [k, v] : groups) out.push_back(v);
    return out;
}
```

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 查詢、插入、刪除 | 平均 O(1)，最壞 O(n) | O(1) |
| 擴容 | 單次 O(n)，均攤 O(1) | O(n) |
| 整體儲存 | — | O(n) |

## 7. 常見錯誤

1. **用可變物件當 key**：Python 的 `list` 不能當 key（要轉 `tuple`）；放進去之後再修改 key 物件，會再也找不到。
2. **開放定址刪除時直接清空**：後面的 key 會找不到。
3. **依賴 `unordered_map` 的順序**：它沒有順序；需要有序用 `map`／排序。
4. **以為雜湊表必定是 O(1)**：最壞情況 O(n)；在競賽中有人會刻意構造碰撞。

## 練習

- [49](https://leetcode.com/problems/group-anagrams/)（本篇例題）
- [706. Design HashMap](https://leetcode.com/problems/design-hashmap/)：用本篇的實作
- [242. Valid Anagram](https://leetcode.com/problems/valid-anagram/)、[387. First Unique Character in a String](https://leetcode.com/problems/first-unique-character-in-a-string/)：計數

下一篇：[01-5 鏈結串列的基本操作](/articles/01/05_linked_list_operations)。
