---
title: 11-5. 字典樹（Trie）
order: 5
description: 把字串一個字元一個字元存成樹，共同前綴共用節點；實作插入、搜尋、前綴查詢與萬用字元搜尋，並用二進位字典樹在 O(32) 內找最大 XOR
tags:
  - 字典樹
  - Trie
  - 字串
  - 位元運算
date: '2026-12-06'
draft: false
---

# 字典樹（Trie）

**字典樹**把一組字串存成一棵樹：從根到某個節點的路徑代表一個前綴，**共同前綴共用同一條路徑**。每個節點記錄「有沒有字串在這裡結束」。

```
插入 "car"、"cat"、"do"：
        (根)
       /    \
      c      d
      |      |
      a      o*
     / \
    r*  t*         （* 代表有字串在這裡結束）
```

| 操作 | 時間 |
|---|---|
| 插入一個長度 L 的字串 | O(L) |
| 查詢一個字串在不在 | O(L) |
| 查詢有沒有字串以某個前綴開頭 | O(前綴長度) |

和雜湊表比，字典樹的優勢是**前綴**相關的查詢；而且在搜尋時可以**一個字元一個字元地剪枝**（見 [Word Search II](/articles/07/02_backtracking)）。

## 1. 實作

### 例題 1：[208. Implement Trie (Prefix Tree)](https://leetcode.com/problems/implement-trie-prefix-tree/)

```python
class TrieNode:
    __slots__ = ('children', 'is_end')

    def __init__(self):
        self.children = {}
        self.is_end = False


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_end = True

    def _walk(self, s):
        node = self.root
        for ch in s:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def search(self, word):
        node = self._walk(word)
        return node is not None and node.is_end

    def starts_with(self, prefix):
        return self._walk(prefix) is not None
```

C++ 版本（只有小寫字母時，用長度 26 的陣列比雜湊表快）：

```cpp
struct Trie {
    struct Node {
        int next[26];
        bool isEnd = false;
        Node() { fill(next, next + 26, -1); }
    };
    vector<Node> nodes{Node()};
    void insert(const string& w) {
        int cur = 0;
        for (char ch : w) {
            int c = ch - 'a';
            if (nodes[cur].next[c] == -1) {
                nodes[cur].next[c] = nodes.size();
                nodes.emplace_back();
            }
            cur = nodes[cur].next[c];
        }
        nodes[cur].isEnd = true;
    }
    int walk(const string& s) const {
        int cur = 0;
        for (char ch : s) {
            cur = nodes[cur].next[ch - 'a'];
            if (cur == -1) return -1;
        }
        return cur;
    }
    bool search(const string& w) const { int n = walk(w); return n != -1 && nodes[n].isEnd; }
    bool startsWith(const string& p) const { return walk(p) != -1; }
};
```

（用一個 `vector` 存所有節點、用索引代替指標，記憶體連續，也不用手動釋放。）

## 2. 萬用字元搜尋

### 例題 2：[211. Design Add and Search Words Data Structure](https://leetcode.com/problems/design-add-and-search-words-data-structure/)

搜尋的字串可以含 `.`，代表任意一個字母。遇到 `.` 時，要嘗試**所有**子節點——用 DFS。

```python
class WordDictionary:
    def __init__(self):
        self.root = TrieNode()

    def add_word(self, word):
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_end = True

    def search(self, word):
        def dfs(node, i):
            if i == len(word):
                return node.is_end
            ch = word[i]
            if ch == '.':
                return any(dfs(child, i + 1) for child in node.children.values())
            child = node.children.get(ch)
            return child is not None and dfs(child, i + 1)
        return dfs(self.root, 0)
```

## 3. 利用前綴結構

### 例題 3：[720. Longest Word in Dictionary](https://leetcode.com/problems/longest-word-in-dictionary/)

找最長的單字，它的**每一個前綴**也都在字典裡；長度相同時取字典序最小的。

插入所有單字後，從根出發 DFS，**只走「is_end 為真」的節點**——能走到的節點，代表一路上的每個前綴都是單字。

```python
def longest_word(words):
    trie = Trie()
    for w in words:
        trie.insert(w)
    best = ''
    stack = [(trie.root, '')]
    while stack:
        node, word = stack.pop()
        if len(word) > len(best) or (len(word) == len(best) and word < best):
            best = word
        for ch, child in node.children.items():
            if child.is_end:
                stack.append((child, word + ch))
    return best
```

### 例題 4：[1268. Search Suggestions System](https://leetcode.com/problems/search-suggestions-system/)

使用者每輸入一個字元，就推薦字典序最小的 3 個以目前輸入為前綴的產品。在每個節點存「經過這裡的前 3 小的產品」：把產品**排序後**依序插入，每個節點只保留最先到的 3 個。

```python
class SuggestNode:
    def __init__(self):
        self.children = {}
        self.top = []


def suggested_products(products, search_word):
    root = SuggestNode()
    for p in sorted(products):
        node = root
        for ch in p:
            node = node.children.setdefault(ch, SuggestNode())
            if len(node.top) < 3:
                node.top.append(p)
    out, node = [], root
    for ch in search_word:
        node = node.children.get(ch) if node else None
        out.append(node.top if node else [])
    return out
```

## 4. 二進位字典樹：最大 XOR

### 例題 5：[421. Maximum XOR of Two Numbers in an Array](https://leetcode.com/problems/maximum-xor-of-two-numbers-in-an-array/)

陣列中兩個數 XOR 的最大值。暴力 `O(n²)`。

把每個數的二進位（從最高位開始，固定 31 位）插入字典樹。對每個數 `x`，從最高位開始往下走：**盡量走和 `x` 這一位相反的分支**（這一位 XOR 會是 1）；沒有才走相同的。高位的 1 比所有低位加起來都大，所以這個貪心是對的。

```python
def find_maximum_xor(nums):
    BITS = 31
    root = {}
    for x in nums:
        node = root
        for b in range(BITS - 1, -1, -1):
            node = node.setdefault(x >> b & 1, {})
    best = 0
    for x in nums:
        node, cur = root, 0
        for b in range(BITS - 1, -1, -1):
            want = 1 - (x >> b & 1)          # 想要相反的位
            if want in node:
                cur |= 1 << b
                node = node[want]
            else:
                node = node[1 - want]
        best = max(best, cur)
    return best
```

## 5. 常見錯誤

1. **搜尋整個字串時只檢查路徑存在**：還要檢查 `is_end`，否則 `"ca"` 會被當成 `"car"` 的一部分而回傳存在。
2. **萬用字元搜尋只走第一個子節點**：`.` 要嘗試全部。
3. **二進位字典樹的位數不固定**：每個數都要從同一個最高位開始插入。
4. **節點用了 `__slots__` 卻想動態加屬性**（例如 1268 的 `top`）：會報錯；要嘛把屬性列進 `__slots__`，要嘛另外定義節點類別。
5. **用字典樹做只需要「整個字串在不在」的事**：雜湊集合更簡單。

## 練習

- [208](https://leetcode.com/problems/implement-trie-prefix-tree/)、[211](https://leetcode.com/problems/design-add-and-search-words-data-structure/)、[720](https://leetcode.com/problems/longest-word-in-dictionary/)、[1268](https://leetcode.com/problems/search-suggestions-system/)、[421](https://leetcode.com/problems/maximum-xor-of-two-numbers-in-an-array/)（本篇例題）
- [212. Word Search II](https://leetcode.com/problems/word-search-ii/)：見[網格回溯](/articles/07/02_backtracking)
- [1707. Maximum XOR With an Element From Array](https://leetcode.com/problems/maximum-xor-with-an-element-from-array/)：離線排序＋二進位字典樹
- 技巧課程：[字典樹](/patterns/str-trie)

下一篇：[11-6 樹狀陣列與線段樹](/articles/11/06_fenwick_tree_and_segment_tree)。
