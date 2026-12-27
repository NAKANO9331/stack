---
title: 01-8. 樹與二元搜尋樹
order: 8
description: 樹的術語、四種走訪順序與遞迴設計；二元搜尋樹的搜尋、插入、刪除與驗證，以及平衡的必要性
tags:
  - 樹
  - 二元樹
  - 二元搜尋樹
  - 遞迴
date: '2026-12-06'
draft: false
---

# 樹與二元搜尋樹

**樹**是沒有環的連通圖：有一個**根**，每個節點有若干個**子節點**，除了根以外每個節點恰好有一個**父節點**。**二元樹**是每個節點最多兩個子節點（左、右）的樹。

| 術語 | 意思 |
|---|---|
| 葉節點 | 沒有子節點的節點 |
| 深度 | 從根到這個節點經過幾條邊 |
| 高度 | 從這個節點往下到最深的葉節點經過幾條邊 |
| 子樹 | 某個節點和它所有的後代 |
| 完全二元樹 | 除了最後一層，每層都滿，最後一層從左邊連續排（[堆積](/articles/01/07_heap)就是） |

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def build_tree(values):
    """依 LeetCode 的層序格式建樹：None 代表空節點。"""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = [root]
    i = 1
    for node in queue:
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root
```

## 1. 四種走訪

- **前序**：根 → 左 → 右。
- **中序**：左 → 根 → 右。**二元搜尋樹的中序是遞增的**。
- **後序**：左 → 右 → 根。適合「先算完子樹，再算自己」。
- **層序**：逐層（BFS）。

```python
from collections import deque


def preorder(root):
    return [root.val] + preorder(root.left) + preorder(root.right) if root else []


def inorder(root):
    return inorder(root.left) + [root.val] + inorder(root.right) if root else []


def postorder(root):
    return postorder(root.left) + postorder(root.right) + [root.val] if root else []


def level_order(root):
    out, q = [], deque([root] if root else [])
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        out.append(level)
    return out
```

（不用遞迴的寫法在[迭代 DFS](/articles/06/01_iterative_dfs)。）

## 2. 遞迴設計：以子樹的結果推導

樹的題目幾乎都是遞迴：**假設函式對左右子樹已經能給出正確答案，只要想清楚如何用它們組合出自己的答案**，再處理空節點的情況。

### 例題 1：[104. Maximum Depth of Binary Tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/)

```python
def max_depth(root):
    if not root:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))
```

### 例題 2：[110. Balanced Binary Tree](https://leetcode.com/problems/balanced-binary-tree/)

每個節點的左右子樹高度差都不超過 1。讓函式**同時回傳高度和是否平衡**（用 −1 代表不平衡），避免每個節點重新算高度造成 O(n²)。

```python
def is_balanced(root):
    def height(node):
        if not node:
            return 0
        lh, rh = height(node.left), height(node.right)
        if lh < 0 or rh < 0 or abs(lh - rh) > 1:
            return -1                        # 不平衡，一路往上傳
        return 1 + max(lh, rh)
    return height(root) >= 0
```

## 3. 二元搜尋樹（BST）

每個節點：**左子樹的值都比它小，右子樹的值都比它大**。所以搜尋時每一步都能排除一半（像二分搜尋）。

### 例題 3：[700. Search in a Binary Search Tree](https://leetcode.com/problems/search-in-a-binary-search-tree/) 與 [701. Insert into a Binary Search Tree](https://leetcode.com/problems/insert-into-a-binary-search-tree/)

```python
def search_bst(root, val):
    while root and root.val != val:
        root = root.left if val < root.val else root.right
    return root


def insert_bst(root, val):
    if not root:
        return TreeNode(val)
    if val < root.val:
        root.left = insert_bst(root.left, val)
    else:
        root.right = insert_bst(root.right, val)
    return root
```

### 例題 4：[450. Delete Node in a BST](https://leetcode.com/problems/delete-node-in-a-bst/)

刪除有三種情況：

1. 葉節點：直接刪。
2. 只有一個子節點：用子節點取代它。
3. 有兩個子節點：用**右子樹的最小值**（後繼）取代它的值，再到右子樹刪掉那個後繼。

```python
def delete_node(root, key):
    if not root:
        return None
    if key < root.val:
        root.left = delete_node(root.left, key)
    elif key > root.val:
        root.right = delete_node(root.right, key)
    else:
        if not root.left:
            return root.right
        if not root.right:
            return root.left
        succ = root.right
        while succ.left:
            succ = succ.left                 # 右子樹最左邊 = 比它大的最小值
        root.val = succ.val
        root.right = delete_node(root.right, succ.val)
    return root
```

### 例題 5：[98. Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/)

常見的錯誤是只比較節點和它的直接子節點。正確做法：每個節點的值必須落在祖先決定的**範圍** `(low, high)` 裡。

```python
def is_valid_bst(root, low=float('-inf'), high=float('inf')):
    if not root:
        return True
    if not low < root.val < high:
        return False
    return is_valid_bst(root.left, low, root.val) and is_valid_bst(root.right, root.val, high)
```

C++ 版本：

```cpp
struct TreeNode {
    int val;
    TreeNode *left, *right;
    TreeNode(int v) : val(v), left(nullptr), right(nullptr) {}
};

bool validBST(TreeNode* node, long long low, long long high) {
    if (!node) return true;
    if (node->val <= low || node->val >= high) return false;
    return validBST(node->left, low, node->val) && validBST(node->right, node->val, high);
}

bool isValidBST(TreeNode* root) { return validBST(root, LLONG_MIN, LLONG_MAX); }
```

## 4. 平衡的必要性

BST 的操作是 `O(高度)`。依序插入 1、2、3、…、n，樹會變成一條往右的鏈，高度 n，退化成鏈結串列。**平衡樹**（AVL 樹、紅黑樹）在插入刪除時旋轉，保證高度是 `O(log n)`。實務上不需要自己寫：C++ 的 `set`／`map` 就是紅黑樹；Python 沒有內建，可以用排序陣列＋`bisect`，或第三方的 `sortedcontainers`。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 走訪 | O(n) | O(h) |
| BST 搜尋、插入、刪除 | O(h)；平衡時 O(log n)，最壞 O(n) | O(h) |
| 驗證 BST | O(n) | O(h) |

`h` 為樹高。

## 6. 常見錯誤

1. **驗證 BST 只比較直接的子節點**：右子樹裡的某個值可能比祖先小。
2. **刪除有兩個子節點的節點時直接接上**：要用後繼（或前驅）取代。
3. **遞迴沒有處理空節點**：`None.val` 會報錯。
4. **重新計算高度**：平衡判斷要在同一次遞迴中回傳高度。
5. **用 `float('-inf')` 在 C++ 的 int 比較**：邊界用 `long long` 的極值。

## 練習

- [104](https://leetcode.com/problems/maximum-depth-of-binary-tree/)、[110](https://leetcode.com/problems/balanced-binary-tree/)、[700](https://leetcode.com/problems/search-in-a-binary-search-tree/)、[701](https://leetcode.com/problems/insert-into-a-binary-search-tree/)、[450](https://leetcode.com/problems/delete-node-in-a-bst/)、[98](https://leetcode.com/problems/validate-binary-search-tree/)（本篇例題）
- 更多樹的題目：[第 5 章](/articles/05/04_binary_tree)
- 技巧課程：[樹的 DFS](/patterns/tree-dfs)、[樹的 BFS](/patterns/tree-bfs)

下一篇：[01-9 圖的表示法與基本走訪](/articles/01/09_graph)。
