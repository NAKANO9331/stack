---
title: 05-4. 二元樹的典型問題
order: 4
description: 層序走訪的變形、對稱判斷、由前序與中序重建二元樹、最近共同祖先，以及序列化與反序列化
tags:
  - 二元樹
  - 遞迴
  - BFS
  - 最近共同祖先
date: '2026-12-06'
draft: false
---

# 二元樹的典型問題

基本走訪在[樹的入門](/articles/01/08_tree)，迭代寫法在[迭代 DFS](/articles/06/01_iterative_dfs)。本篇整理五類典型問題。

```python
from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
```

## 1. 層序走訪的變形

模板：佇列裡是「目前這一層」的所有節點，**先記下這一層的大小**再處理，就能逐層分開。

### 例題 1：[102. Binary Tree Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/)、[103. Zigzag](https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/)、[199. Right Side View](https://leetcode.com/problems/binary-tree-right-side-view/)

```python
def level_order(root):
    out, q = [], deque([root] if root else [])
    while q:
        level = []
        for _ in range(len(q)):                  # 只處理這一層的節點
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        out.append(level)
    return out


def zigzag_level_order(root):
    return [level if i % 2 == 0 else level[::-1] for i, level in enumerate(level_order(root))]


def right_side_view(root):
    return [level[-1] for level in level_order(root)]
```

### 例題 2：[111. Minimum Depth of Binary Tree](https://leetcode.com/problems/minimum-depth-of-binary-tree/)

根到**最近的葉節點**的節點數。BFS 遇到的第一個葉節點就是答案，不用走完整棵樹。

```python
def min_depth(root):
    if not root:
        return 0
    q = deque([(root, 1)])
    while q:
        node, d = q.popleft()
        if not node.left and not node.right:
            return d
        for child in (node.left, node.right):
            if child:
                q.append((child, d + 1))
```

（遞迴寫法要小心：只有一邊有子樹時，不能取 `min(左, 右)`，因為空的那邊不是葉節點。）

## 2. 同時遞迴兩棵樹

### 例題 3：[101. Symmetric Tree](https://leetcode.com/problems/symmetric-tree/)

判斷是否鏡像對稱。遞迴函式同時看**兩個**節點：外側對外側、內側對內側。

```python
def is_symmetric(root):
    def mirror(a, b):
        if not a or not b:
            return a is b                        # 兩個都空才對稱
        return a.val == b.val and mirror(a.left, b.right) and mirror(a.right, b.left)
    return mirror(root.left, root.right) if root else True
```

## 3. 由走訪結果重建

### 例題 4：[105. Construct Binary Tree from Preorder and Inorder Traversal](https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/)

節點值互不相同。**前序的第一個是根**；在中序裡找到根的位置，左邊是左子樹、右邊是右子樹；左子樹的大小決定了前序裡哪一段屬於左子樹。用雜湊表記住中序中每個值的位置，避免每次線性搜尋。

```python
def build_tree(preorder, inorder):
    pos = {v: i for i, v in enumerate(inorder)}
    it = iter(preorder)                          # 依前序順序一個一個拿根

    def build(lo, hi):                           # 中序的 [lo, hi]
        if lo > hi:
            return None
        root = TreeNode(next(it))
        mid = pos[root.val]
        root.left = build(lo, mid - 1)           # 一定要先建左子樹：前序是根、左、右
        root.right = build(mid + 1, hi)
        return root

    return build(0, len(inorder) - 1)
```

[106](https://leetcode.com/problems/construct-binary-tree-from-inorder-and-postorder-traversal/)（中序＋後序）同理：**後序的最後一個是根**，從後面往前拿，而且要**先建右子樹**。

```python
def build_tree_post(inorder, postorder):
    pos = {v: i for i, v in enumerate(inorder)}
    it = iter(reversed(postorder))

    def build(lo, hi):
        if lo > hi:
            return None
        root = TreeNode(next(it))
        mid = pos[root.val]
        root.right = build(mid + 1, hi)          # 倒著拿是根、右、左
        root.left = build(lo, mid - 1)
        return root

    return build(0, len(inorder) - 1)
```

C++ 版本（前序＋中序）：

```cpp
struct TreeNode {
    int val;
    TreeNode *left, *right;
    TreeNode(int v) : val(v), left(nullptr), right(nullptr) {}
};

TreeNode* buildRange(const vector<int>& pre, int& p, unordered_map<int, int>& pos, int lo, int hi) {
    if (lo > hi) return nullptr;
    TreeNode* root = new TreeNode(pre[p++]);
    int mid = pos[root->val];
    root->left = buildRange(pre, p, pos, lo, mid - 1);
    root->right = buildRange(pre, p, pos, mid + 1, hi);
    return root;
}

TreeNode* buildTree(const vector<int>& preorder, const vector<int>& inorder) {
    unordered_map<int, int> pos;
    for (int i = 0; i < (int)inorder.size(); i++) pos[inorder[i]] = i;
    int p = 0;
    return buildRange(preorder, p, pos, 0, (int)inorder.size() - 1);
}
```

## 4. 最近共同祖先

### 例題 5：[236. Lowest Common Ancestor of a Binary Tree](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/)

兩個節點 `p`、`q` 最深的共同祖先（節點可以是自己的祖先）。

函式回傳「這棵子樹裡找到的 `p` 或 `q`」（找到 LCA 時回傳 LCA）：

- 自己就是 `p` 或 `q`：回傳自己。
- 左右子樹**都**有回傳：`p`、`q` 分在兩邊，自己就是 LCA。
- 只有一邊有：把那一邊的結果往上傳。

<graph-viz data-id="tree-lca"></graph-viz>

```python
def lowest_common_ancestor(root, p, q):
    if root is None or root is p or root is q:
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    if left and right:
        return root
    return left or right
```

### 例題 6：[235. Lowest Common Ancestor of a Binary Search Tree](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/)

在 BST 裡更簡單：`p`、`q` 都比目前節點小就往左，都比較大就往右；否則（分在兩邊或其中一個就是自己）目前節點就是答案。

```python
def lca_bst(root, p, q):
    while root:
        if p.val < root.val and q.val < root.val:
            root = root.left
        elif p.val > root.val and q.val > root.val:
            root = root.right
        else:
            return root
```

## 5. 序列化與反序列化

### 例題 7：[297. Serialize and Deserialize Binary Tree](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/)

把樹轉成字串，再從字串還原出同一棵樹。用**前序**，空節點寫成 `#`：有了空節點的標記，前序就能唯一決定一棵樹。

```python
def serialize(root):
    out = []

    def go(node):
        if not node:
            out.append('#')
            return
        out.append(str(node.val))
        go(node.left)
        go(node.right)
    go(root)
    return ','.join(out)


def deserialize(data):
    it = iter(data.split(','))

    def go():
        v = next(it)
        if v == '#':
            return None
        node = TreeNode(int(v))
        node.left = go()
        node.right = go()
        return node
    return go()
```

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 層序走訪 | O(n) | O(w) |
| 對稱判斷 | O(n) | O(h) |
| 由走訪結果重建 | O(n) | O(n) |
| 最近共同祖先（一般二元樹） | O(n) | O(h) |
| 最近共同祖先（BST） | O(h) | O(1) |
| 序列化、反序列化 | O(n) | O(n) |

`h` 為樹高，`w` 為單層的最大節點數。

## 7. 常見錯誤

1. **層序走訪沒有先記下這一層的大小**：新加入的下一層節點會混進來。
2. **最小深度把「只有一邊有子樹」的節點當成葉節點**。
3. **重建時先建右子樹**（前序＋中序）：前序的順序是根、左、右，要先建左。
4. **LCA 用值比較而不是節點比較**：值可能重複；題目給的是節點。
5. **序列化沒有標記空節點**：只有前序無法唯一還原樹的形狀。

## 練習

- [102](https://leetcode.com/problems/binary-tree-level-order-traversal/)、[103](https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/)、[199](https://leetcode.com/problems/binary-tree-right-side-view/)、[111](https://leetcode.com/problems/minimum-depth-of-binary-tree/)、[101](https://leetcode.com/problems/symmetric-tree/)、[105](https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/)、[106](https://leetcode.com/problems/construct-binary-tree-from-inorder-and-postorder-traversal/)、[236](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-tree/)、[235](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/)、[297](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/)（本篇例題）
- [543. Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/)、[124. Binary Tree Maximum Path Sum](https://leetcode.com/problems/binary-tree-maximum-path-sum/)：見[樹形 DP](/articles/10/08_tree_dp)
- 技巧課程：[樹的 DFS](/patterns/tree-dfs)、[樹的 BFS](/patterns/tree-bfs)

下一篇：[05-5 N 元樹與平衡樹](/articles/05/05_tree)。
