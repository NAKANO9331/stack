---
title: 06-1. 迭代式 DFS
order: 1
description: 以顯式堆疊改寫前序、中序、後序走訪與圖的 DFS，避免遞迴深度限制，並區分進入與離開節點的時機
tags:
  - 堆疊
  - DFS
  - 二元樹走訪
  - 迭代
date: '2026-12-06'
draft: false
---

# 迭代式 DFS

遞迴呼叫時，執行環境以**呼叫堆疊**保存尚未完成的函式狀態，並於子呼叫結束後恢復。因此任何遞迴 DFS 皆可改寫為使用顯式堆疊的迴圈。

需要改寫的情況：

- **Python 的遞迴深度預設約 1000**。一條長鏈的樹或圖（例如 10⁵ 個節點排成一直線）使用遞迴會超過深度限制。
- 有些題目需要**暫停、繼續**走訪（例如迭代器，見 [06-5](/articles/06/05_design_problems) 的 173 題）。
- 題目明確要求非遞迴實作。

本篇的樹節點：

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
```

## 1. 前序走訪

前序是「根 → 左 → 右」。用堆疊時，彈出一個節點就**立刻處理**它，然後把子節點推入。因為堆疊是後進先出，要**先推右、再推左**，左邊才會先被處理。

### 例題 1：[144. Binary Tree Preorder Traversal](https://leetcode.com/problems/binary-tree-preorder-traversal/)

```python
def preorder_traversal(root):
    out = []
    stack = [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node.val)
        if node.right:
            stack.append(node.right)     # 先推右
        if node.left:
            stack.append(node.left)      # 後推左 → 先處理左
    return out
```

## 2. 中序走訪

中序是「左 → 根 → 右」。一個節點要等它**整個左子樹**都處理完才能處理。做法：

1. 從目前的節點一路往左走，沿路把節點推入堆疊。
2. 走到底（`None`）時，彈出堆疊頂端：它的左子樹已經處理完，處理它。
3. 轉向它的右子樹，回到步驟 1。

### 例題 2：[94. Binary Tree Inorder Traversal](https://leetcode.com/problems/binary-tree-inorder-traversal/)

```python
def inorder_traversal(root):
    out, stack = [], []
    node = root
    while node or stack:
        while node:                      # 1. 一路往左
            stack.append(node)
            node = node.left
        node = stack.pop()               # 2. 左邊處理完了
        out.append(node.val)
        node = node.right                # 3. 換右子樹
    return out
```

C++ 版本：

```cpp
struct TreeNode {
    int val;
    TreeNode *left, *right;
    TreeNode(int v) : val(v), left(nullptr), right(nullptr) {}
};

vector<int> inorderTraversal(TreeNode* root) {
    vector<int> out;
    stack<TreeNode*> st;
    TreeNode* node = root;
    while (node || !st.empty()) {
        while (node) { st.push(node); node = node->left; }
        node = st.top(); st.pop();
        out.push_back(node->val);
        node = node->right;
    }
    return out;
}
```

中序走訪有一個重要性質：**二元搜尋樹的中序走訪是遞增的**。許多 BST 題目（驗證 BST、第 k 小、兩數之和）都靠它。

## 3. 後序走訪

後序是「左 → 右 → 根」：一個節點要等**兩個子樹**都處理完。最通用的做法是在堆疊裡多存一個旗標，表示這個節點的子節點是否已經展開：

- 第一次彈出（`visited = False`）：把自己以 `visited = True` 推回去，再推入右、左子節點。
- 第二次彈出（`visited = True`）：兩個子樹都處理完了，處理自己。

### 例題 3：[145. Binary Tree Postorder Traversal](https://leetcode.com/problems/binary-tree-postorder-traversal/)

```python
def postorder_traversal(root):
    out = []
    stack = [(root, False)] if root else []
    while stack:
        node, visited = stack.pop()
        if visited:
            out.append(node.val)         # 離開：子樹都處理完了
        else:
            stack.append((node, True))   # 先把「離開」排進去
            if node.right:
                stack.append((node.right, False))
            if node.left:
                stack.append((node.left, False))
    return out
```

這個「進入／離開」的寫法可以**模擬任何遞迴**：遞迴函式裡「呼叫子節點之前」的程式碼放在第一次彈出時做，「呼叫之後」的程式碼放在第二次彈出時做。三種走訪都能用它寫，只是推入的順序不同。

另一個常見的技巧：前序「根 → 右 → 左」的結果反過來，就是後序「左 → 右 → 根」。簡短，但只適合輸出順序，不適合需要在子樹處理完時做計算的題目。

### 例題 4：[590. N-ary Tree Postorder Traversal](https://leetcode.com/problems/n-ary-tree-postorder-traversal/)

N 元樹（每個節點有任意多個子節點 `children`）的後序走訪。同樣用旗標，子節點要**反著推入**，第一個子節點才會先被處理。

```python
class Node:
    def __init__(self, val=None, children=None):
        self.val = val
        self.children = children or []


def postorder_nary(root):
    out = []
    stack = [(root, False)] if root else []
    while stack:
        node, visited = stack.pop()
        if visited:
            out.append(node.val)
        else:
            stack.append((node, True))
            for child in reversed(node.children):
                stack.append((child, False))
    return out
```

## 4. 圖的迭代 DFS

在圖上，還要處理「走過的點不要再走」。最簡單的寫法是彈出時檢查：

```python
def dfs_iterative(graph, start):
    """graph[u] 是 u 的鄰居列表。回傳拜訪順序（和遞迴版相同）。"""
    seen = set()
    order = []
    stack = [start]
    while stack:
        u = stack.pop()
        if u in seen:
            continue                     # 同一個點可能被推入多次，彈出時再檢查
        seen.add(u)
        order.append(u)
        for v in reversed(graph[u]):     # 反著推，才會照鄰居原本的順序拜訪
            if v not in seen:
                stack.append(v)
    return order
```

注意它和 BFS 的差別：BFS 在**推入時**標記，這裡在**彈出時**標記。如果在推入時就標記，拜訪順序會和遞迴 DFS 不同（而且在需要「真正的 DFS 順序」的題目，例如拓撲排序、找環，會出錯）。

需要「離開節點的時間點」（例如[拓撲排序](/articles/08/03_topological_sort)的後序、[Tarjan](/articles/08/08_scc_tarjan)）時，用上面的「進入／離開」旗標寫法。

### 例題 5：計算每個節點的子樹大小（需要「離開」時間點）

給一棵以 `0` 為根的樹（`n` 個節點、`n − 1` 條無向邊），求每個節點的子樹大小。子樹大小 = 1 + 所有子節點的子樹大小，必須在子節點都處理完之後才能算——典型的後序。

```python
def subtree_sizes(n, edges):
    graph = [[] for _ in range(n)]
    for a, b in edges:
        graph[a].append(b)
        graph[b].append(a)
    size = [1] * n
    parent = [-1] * n
    stack = [(0, False)]
    while stack:
        u, leaving = stack.pop()
        if leaving:
            if parent[u] != -1:
                size[parent[u]] += size[u]   # 子樹算完了，加到父節點
            continue
        stack.append((u, True))
        for v in graph[u]:
            if v != parent[u]:
                parent[v] = u
                stack.append((v, False))
    return size
```

這個寫法沒有遞迴，所以 `n = 10⁵` 的一直線的樹也不會出問題。

## 5. 遞迴與迭代的選擇

| | 遞迴 | 迭代 |
|---|---|---|
| 程式碼 | 短、直覺 | 長一點，要自己管狀態 |
| 深度限制 | Python 約 1000（可以調高，但有風險） | 只受記憶體限制 |
| 暫停／繼續 | 困難 | 容易（堆疊就是狀態） |
| 建議 | 樹不深、題目單純時 | 可能很深的圖或樹；需要迭代器時 |

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 樹的前序、中序、後序 | O(n) | O(h) |
| 圖的迭代 DFS | O(V + E) | O(V + E) |

圖的版本在彈出時才標記，同一節點可能重複推入，因此堆疊最多有 O(E) 個元素。

## 7. 常見錯誤

1. **前序推入順序反了**：要先推右再推左。
2. **中序在彈出前就處理節點**：要等左邊走到底、彈出時才處理。
3. **後序只用一個布林變數**：每個節點都要有自己的旗標，存在堆疊裡。
4. **圖的 DFS 在推入時標記走過**：順序會和遞迴不同。
5. **以為調高 `sys.setrecursionlimit` 即可解決**：深度過大仍可能讓 Python 直譯器本身崩潰。

## 練習

- [144](https://leetcode.com/problems/binary-tree-preorder-traversal/)、[94](https://leetcode.com/problems/binary-tree-inorder-traversal/)、[145](https://leetcode.com/problems/binary-tree-postorder-traversal/)、[590](https://leetcode.com/problems/n-ary-tree-postorder-traversal/)（本篇例題）
- [230. Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/)：中序走訪到第 k 個就停
- [98. Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/)：中序是否嚴格遞增
- 技巧課程：[樹的 DFS](/patterns/tree-dfs)

下一篇：[06-2 單調堆疊：下一個更大元素](/articles/06/02_next_greater_element)。
