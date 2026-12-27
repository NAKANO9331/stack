---
title: 05-5. N 元樹與平衡樹
order: 5
description: N 元樹的走訪與深度、二元搜尋樹的第 k 小元素與轉換、由排序陣列建立平衡 BST，以及 AVL 樹的旋轉
tags:
  - 樹
  - N 元樹
  - 二元搜尋樹
  - AVL 樹
date: '2026-12-06'
draft: false
---

# N 元樹與平衡樹

## 1. N 元樹

每個節點有任意多個子節點，存在 `children` 串列裡。二元樹的寫法幾乎都能直接推廣：把「左、右」換成「對每個子節點」。

```python
class Node:
    def __init__(self, val=None, children=None):
        self.val = val
        self.children = children or []
```

### 例題 1：[589. N-ary Tree Preorder Traversal](https://leetcode.com/problems/n-ary-tree-preorder-traversal/)、[559. Maximum Depth of N-ary Tree](https://leetcode.com/problems/maximum-depth-of-n-ary-tree/)、[429. N-ary Tree Level Order Traversal](https://leetcode.com/problems/n-ary-tree-level-order-traversal/)

```python
from collections import deque


def preorder_nary(root):
    out, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node.val)
        stack.extend(reversed(node.children))    # 反著推，第一個子節點才會先被處理
    return out


def max_depth_nary(root):
    if not root:
        return 0
    return 1 + max((max_depth_nary(c) for c in root.children), default=0)


def level_order_nary(root):
    out, q = [], deque([root] if root else [])
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            q.extend(node.children)
        out.append(level)
    return out
```

## 2. 二元搜尋樹的進階操作

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def inorder(root):
    return inorder(root.left) + [root.val] + inorder(root.right) if root else []
```

### 例題 2：[230. Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/)

中序走訪是遞增的，走到第 `k` 個就停（用迭代寫法才能提早停下）。

```python
def kth_smallest(root, k):
    stack, node = [], root
    while True:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.val
        node = node.right
```

### 例題 3：[108. Convert Sorted Array to Binary Search Tree](https://leetcode.com/problems/convert-sorted-array-to-binary-search-tree/)

把排序陣列變成**高度平衡**的 BST：每次取中間的數當根，左右兩半遞迴。左右子樹的大小最多差 1，所以高度是 `O(log n)`。

```python
def sorted_array_to_bst(nums):
    def build(lo, hi):
        if lo > hi:
            return None
        mid = (lo + hi) // 2
        return TreeNode(nums[mid], build(lo, mid - 1), build(mid + 1, hi))
    return build(0, len(nums) - 1)
```

### 例題 4：[1382. Balance a Binary Search Tree](https://leetcode.com/problems/balance-a-binary-search-tree/)

把任意 BST 變成平衡的：**中序走訪得到排序陣列**，再用上一題的方法重建。

```python
def balance_bst(root):
    return sorted_array_to_bst(inorder(root))
```

### 例題 5：[426. Convert Binary Search Tree to Sorted Doubly Linked List](https://leetcode.com/problems/convert-binary-search-tree-to-sorted-doubly-linked-list/)（會員題）

原地把 BST 變成**環狀**的排序雙向串列（`left` 當 prev、`right` 當 next）。中序走訪時，把每個節點接在「上一個走訪到的節點」後面，最後頭尾相接。

```python
def tree_to_doubly_list(root):
    if not root:
        return None
    first = last = None

    def go(node):
        nonlocal first, last
        if not node:
            return
        go(node.left)
        if last:
            last.right, node.left = node, last
        else:
            first = node
        last = node
        go(node.right)

    go(root)
    last.right, first.left = first, last       # 接成環
    return first
```

## 3. AVL 樹

普通的 BST 依序插入 1、2、3、… 會退化成一條鏈。**AVL 樹**要求每個節點的左右子樹高度差（平衡因子）不超過 1；插入後如果某個節點失衡，就用**旋轉**修好。

```
右旋（左邊太高時）：
        y                x
       / \              / \
      x   C    ──►     A   y
     / \                  / \
    A   B                B   C
```

旋轉只改幾個指標，而且保持 BST 的性質（A < x < B < y < C）。

失衡有四種情況（看「太高的那一邊」的子樹往哪裡長）：

| 情況 | 說明 | 修法 |
|---|---|---|
| LL | 左子樹的左邊太高 | 右旋一次 |
| RR | 右子樹的右邊太高 | 左旋一次 |
| LR | 左子樹的右邊太高 | 左子節點先左旋，再右旋 |
| RL | 右子樹的左邊太高 | 右子節點先右旋，再左旋 |

```python
class AVLNode:
    __slots__ = ('val', 'left', 'right', 'height')

    def __init__(self, val):
        self.val, self.left, self.right, self.height = val, None, None, 1


def _h(node):
    return node.height if node else 0


def _update(node):
    node.height = 1 + max(_h(node.left), _h(node.right))


def _rotate_right(y):
    x = y.left
    y.left, x.right = x.right, y
    _update(y)
    _update(x)
    return x


def _rotate_left(x):
    y = x.right
    x.right, y.left = y.left, x
    _update(x)
    _update(y)
    return y


def avl_insert(node, val):
    """插入 val（重複的值放右邊），回傳新的子樹根。"""
    if not node:
        return AVLNode(val)
    if val < node.val:
        node.left = avl_insert(node.left, val)
    else:
        node.right = avl_insert(node.right, val)
    _update(node)
    balance = _h(node.left) - _h(node.right)
    if balance > 1:                              # 左邊太高
        if _h(node.left.left) < _h(node.left.right):
            node.left = _rotate_left(node.left)  # LR：先把它變成 LL
        return _rotate_right(node)
    if balance < -1:                             # 右邊太高
        if _h(node.right.right) < _h(node.right.left):
            node.right = _rotate_right(node.right)   # RL：先把它變成 RR
        return _rotate_left(node)
    return node
```

插入後最多只需要在一個節點做一次（單或雙）旋轉，整體 `O(log n)`。實務上直接用語言提供的有序容器（C++ `set`／`map` 是紅黑樹，原理類似但規則不同）。

C++ 版本（右旋）：

```cpp
struct AVL {
    int val, height = 1;
    AVL *left = nullptr, *right = nullptr;
    AVL(int v) : val(v) {}
};

int h(AVL* n) { return n ? n->height : 0; }

AVL* rotateRight(AVL* y) {
    AVL* x = y->left;
    y->left = x->right;
    x->right = y;
    y->height = 1 + max(h(y->left), h(y->right));
    x->height = 1 + max(h(x->left), h(x->right));
    return x;
}
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| N 元樹走訪、深度 | O(n) | O(h) |
| BST 第 k 小 | O(h + k) | O(h) |
| 由排序陣列建立平衡 BST | O(n) | O(log n) |
| AVL 插入、刪除 | O(log n) | O(log n) |

## 5. 常見錯誤

1. **N 元樹的前序用堆疊時沒有反著推入**：順序會反過來。
2. **建平衡 BST 時 `mid` 的範圍錯**：遞迴要排除 `mid` 本身。
3. **旋轉後沒有更新高度**：要先更新下面的節點（被轉下去的那個），再更新上面的。
4. **AVL 的 LR、RL 只做一次旋轉**：轉完還是不平衡。
5. **426 題忘了把頭尾接成環**。

## 練習

- [589](https://leetcode.com/problems/n-ary-tree-preorder-traversal/)、[559](https://leetcode.com/problems/maximum-depth-of-n-ary-tree/)、[429](https://leetcode.com/problems/n-ary-tree-level-order-traversal/)、[230](https://leetcode.com/problems/kth-smallest-element-in-a-bst/)、[108](https://leetcode.com/problems/convert-sorted-array-to-binary-search-tree/)、[1382](https://leetcode.com/problems/balance-a-binary-search-tree/)、[426](https://leetcode.com/problems/convert-binary-search-tree-to-sorted-doubly-linked-list/)（本篇例題）
- [450. Delete Node in a BST](https://leetcode.com/problems/delete-node-in-a-bst/)：見[樹的入門](/articles/01/08_tree)
- [173. Binary Search Tree Iterator](https://leetcode.com/problems/binary-search-tree-iterator/)：見[設計題](/articles/06/05_design_problems)

下一篇：[05-6 樹上回溯](/articles/05/06_tree_backtracking)。
