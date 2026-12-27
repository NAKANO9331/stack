---
title: 01-2. 基本資料結構：連續儲存與鏈結儲存
order: 2
description: 所有資料結構皆由連續儲存與鏈結儲存組合而成；比較陣列、鏈結串列與樹的操作成本，並依操作需求選擇資料結構
tags:
  - 資料結構
  - 陣列
  - 鏈結串列
  - 樹
date: '2026-12-06'
draft: false
---

# 基本資料結構：連續儲存與鏈結儲存

資料在記憶體中有兩種基本的儲存方式：

1. **連續存放**（陣列）：元素依序存放在一塊連續的記憶體，由起始位址與索引即可直接計算位置。
2. **用指標串連**（鏈結）：每個元素是一個節點，並記錄下一個節點的位址，節點不需要連續存放。

其他資料結構——堆疊、佇列、雜湊表、樹、堆積、圖——都是這兩種方式的組合。

## 1. 陣列與鏈結串列的比較

| 操作 | 陣列 | 鏈結串列 |
|---|---|---|
| 讀第 i 個 | **O(1)** | O(i)，要從頭走 |
| 在尾端加入 | 均攤 **O(1)**（[動態陣列](/articles/01/03_dynamic_array)） | O(1)（有尾指標時） |
| 在開頭加入 | O(n)，全部往後搬 | **O(1)** |
| 在已知節點後面插入／刪除 | O(n)，要搬移 | **O(1)**，改指標 |
| 搜尋某個值 | O(n) | O(n) |
| 記憶體 | 緊密、快取友善 | 每個節點多存指標，分散 |

**實務上陣列通常比較快**，即使理論複雜度一樣：連續的記憶體讓 CPU 快取命中率高。鏈結串列的優勢在「已經拿到節點、要在附近插入刪除」的場景，例如 [LRU 快取](/articles/06/04_lru_lfu_design)。

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def from_list(values):
    """把 Python list 轉成鏈結串列，回傳頭節點。"""
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def get(head, i):
    """讀第 i 個節點的值：要從頭走 i 步。"""
    for _ in range(i):
        head = head.next
    return head.val
```

## 2. 樹：具有分支的鏈結結構

每個節點可以指向**多個**子節點，就是樹。二元搜尋樹（BST）讓「左邊都比較小、右邊都比較大」，平衡時搜尋、插入、刪除都是 `O(log n)`——同時得到陣列（快速查找）和鏈結（快速插入）的部分優點。

| 結構 | 搜尋 | 插入／刪除 | 依序走訪 |
|---|---|---|---|
| 排序陣列 | O(log n)（二分） | O(n) | O(n) |
| 鏈結串列 | O(n) | O(1)（已知位置） | O(n) |
| 平衡 BST | O(log n) | O(log n) | O(n) |
| 雜湊表 | O(1) 平均 | O(1) 平均 | 沒有順序 |

詳見[樹](/articles/01/08_tree)。

## 3. 選擇準則

**先列出題目需要的操作，再選讓這些操作都夠快的結構**：

| 需要 | 選 |
|---|---|
| 依索引讀寫、在尾端加入 | 陣列（Python `list`、C++ `vector`） |
| 判斷存不存在、計數 | 雜湊集合／雜湊表 |
| 反覆取最小（最大）值 | [堆積](/articles/01/07_heap) |
| 後進先出、先進先出 | [堆疊、佇列](/articles/01/06_stack_and_queue) |
| 有序、又要快速插入刪除、找前驅後繼 | 平衡 BST（C++ `set`／`map`） |
| 元素之間的關係（誰連到誰） | [圖](/articles/01/09_graph) |

### 例題：[705. Design HashSet](https://leetcode.com/problems/design-hashset/) 的取捨

key 的範圍是 `0 … 10⁶`。最直接的做法是**直接定址**：開一個長度 10⁶ + 1 的布林陣列，key 就是索引。用空間換到絕對的 O(1)。

```python
class MyHashSet:
    def __init__(self):
        self.present = [False] * (10**6 + 1)

    def add(self, key):
        self.present[key] = True

    def remove(self, key):
        self.present[key] = False

    def contains(self, key):
        return self.present[key]
```

如果 key 的範圍是 10¹⁸，這樣開陣列就不行了，必須用真正的[雜湊表](/articles/01/04_hashmap)。**同一個需求，限制不同，選擇就不同**。

## 4. 常見錯誤

1. **在陣列開頭反覆插入**：每次 O(n)，大量資料時會很慢。需要時用 `collections.deque`。
2. **以為鏈結串列能 O(1) 讀第 i 個**：要從頭走。
3. **在迴圈裡對 list 用 `in`**：O(n²)，改用 set。
4. **只看理論複雜度**：常數和記憶體配置也很重要，陣列通常比鏈結串列快。

## 練習

- [705. Design HashSet](https://leetcode.com/problems/design-hashset/)（本篇例題）
- [707. Design Linked List](https://leetcode.com/problems/design-linked-list/)：自己實作鏈結串列
- [1. Two Sum](https://leetcode.com/problems/two-sum/)：選對結構，O(n²) 變 O(n)

下一篇：[01-3 動態陣列與均攤分析](/articles/01/03_dynamic_array)。
