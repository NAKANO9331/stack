---
title: 05-6. 樹上回溯
order: 6
description: 走訪時維護目前路徑，於葉節點檢查結果並在返回時撤銷；涵蓋所有路徑、路徑總和、根到葉數字和，並以前綴和處理任意向下路徑
tags:
  - 樹
  - 回溯法
  - DFS
  - 前綴和
date: '2026-12-06'
draft: false
---

# 樹上回溯

樹的**路徑**問題包含根到葉與任意兩節點之間兩類。DFS 時維護**目前的路徑**或其統計值，進入節點時加入、離開時撤銷，即為[回溯](/articles/02/06_backtracking)在樹上的應用。

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
```

判斷葉節點：`not node.left and not node.right`。許多題目的「路徑」都要求**結束在葉節點**。

## 1. 收集路徑

### 例題 1：[257. Binary Tree Paths](https://leetcode.com/problems/binary-tree-paths/)

列出所有根到葉的路徑，格式 `"1->2->5"`。

```python
def binary_tree_paths(root):
    out, path = [], []

    def dfs(node):
        if not node:
            return
        path.append(str(node.val))               # 選擇
        if not node.left and not node.right:
            out.append('->'.join(path))
        else:
            dfs(node.left)
            dfs(node.right)
        path.pop()                               # 撤銷

    dfs(root)
    return out
```

### 例題 2：[113. Path Sum II](https://leetcode.com/problems/path-sum-ii/)

找出所有和為 `target` 的根到葉路徑。

```python
def path_sum(root, target):
    out, path = [], []

    def dfs(node, remain):
        if not node:
            return
        path.append(node.val)
        remain -= node.val
        if not node.left and not node.right and remain == 0:
            out.append(path[:])                  # 複製！path 之後還會改
        dfs(node.left, remain)
        dfs(node.right, remain)
        path.pop()

    dfs(root, target)
    return out
```

注意不能在 `remain < 0` 時提早停止：節點值可能是負數。

C++ 版本：

```cpp
struct TreeNode {
    int val;
    TreeNode *left, *right;
    TreeNode(int v) : val(v), left(nullptr), right(nullptr) {}
};

void pathDfs(TreeNode* node, int remain, vector<int>& path, vector<vector<int>>& out) {
    if (!node) return;
    path.push_back(node->val);
    remain -= node->val;
    if (!node->left && !node->right && remain == 0) out.push_back(path);
    pathDfs(node->left, remain, path, out);
    pathDfs(node->right, remain, path, out);
    path.pop_back();
}

vector<vector<int>> pathSum(TreeNode* root, int target) {
    vector<vector<int>> out;
    vector<int> path;
    pathDfs(root, target, path, out);
    return out;
}
```

## 2. 以參數傳遞累積值

如果狀態是**透過參數傳下去**的不可變值（數字、字串），每一層都有自己的副本，回到父節點時自動「撤銷」，不需要手動 pop。

### 例題 3：[129. Sum Root to Leaf Numbers](https://leetcode.com/problems/sum-root-to-leaf-numbers/)

每條根到葉的路徑代表一個數字（例如 1→2→3 是 123），求所有數字的總和。

```python
def sum_numbers(root):
    def dfs(node, cur):
        if not node:
            return 0
        cur = cur * 10 + node.val
        if not node.left and not node.right:
            return cur
        return dfs(node.left, cur) + dfs(node.right, cur)
    return dfs(root, 0)
```

### 例題 4：[1457. Pseudo-Palindromic Paths in a Binary Tree](https://leetcode.com/problems/pseudo-palindromic-paths-in-a-binary-tree/)

節點值是 1～9。一條根到葉路徑上的值如果能**重新排列成回文**，就算一條。能排成回文 ⇔ **出現奇數次的數字最多一個**。用一個 9 位元的 mask 記錄每個數字出現次數的奇偶（XOR 翻轉），到葉節點時檢查 mask 是否最多一個 1：`mask & (mask − 1) == 0`。

```python
def pseudo_palindromic_paths(root):
    def dfs(node, mask):
        if not node:
            return 0
        mask ^= 1 << node.val
        if not node.left and not node.right:
            return 1 if mask & (mask - 1) == 0 else 0
        return dfs(node.left, mask) + dfs(node.right, mask)
    return dfs(root, 0)
```

## 3. 任意向下路徑：前綴和與回溯

### 例題 5：[437. Path Sum III](https://leetcode.com/problems/path-sum-iii/)

路徑不必從根開始、不必在葉結束，但必須**向下**。和為 `target` 的路徑有幾條？

對每個節點，「以它結尾的向下路徑」就是根到它的路徑上的一段。用[前綴和＋雜湊表](/articles/11/01_prefix_sum)：記錄**目前這條根到節點的路徑上**每個前綴和出現的次數；到節點時查 `目前前綴和 − target` 出現幾次。離開節點時要把它的前綴和**撤銷**，否則其他分支會錯誤地用到它。

```python
from collections import defaultdict


def path_sum_iii(root, target):
    count = defaultdict(int)
    count[0] = 1

    def dfs(node, cur):
        if not node:
            return 0
        cur += node.val
        total = count[cur - target]
        count[cur] += 1                          # 選擇：加入這條路徑
        total += dfs(node.left, cur) + dfs(node.right, cur)
        count[cur] -= 1                          # 撤銷：離開這個分支
        return total

    return dfs(root, 0)
```

從 O(n²)（每個節點往下各算一次）降到 O(n)。

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 收集根到葉的路徑 | O(n · h) | O(h) |
| 沿路徑累積數值 | O(n) | O(h) |
| 任意向下路徑（前綴和） | O(n) | O(n) |

收集路徑的時間包含複製結果的成本。

## 5. 常見錯誤

1. **記錄路徑時沒有複製**：`out.append(path)` 讓所有答案共用同一個串列。
2. **把只有一個子節點的節點當成葉節點**：葉節點要兩邊都是空的。
3. **路徑和題用 `remain < 0` 剪枝**：有負數時會漏掉答案。
4. **437 題沒有撤銷雜湊表**：別的分支會數到不在自己路徑上的前綴。
5. **在空節點檢查是否到達葉節點**：一個節點的兩個空子節點會讓同一條路徑被數兩次。

## 練習

- [257](https://leetcode.com/problems/binary-tree-paths/)、[113](https://leetcode.com/problems/path-sum-ii/)、[129](https://leetcode.com/problems/sum-root-to-leaf-numbers/)、[1457](https://leetcode.com/problems/pseudo-palindromic-paths-in-a-binary-tree/)、[437](https://leetcode.com/problems/path-sum-iii/)（本篇例題）
- [112. Path Sum](https://leetcode.com/problems/path-sum/)：只問有沒有
- [988. Smallest String Starting From Leaf](https://leetcode.com/problems/smallest-string-starting-from-leaf/)：比較所有路徑的字串
- 技巧課程：[樹的 DFS](/patterns/tree-dfs)、[子集合回溯](/patterns/bt-subset)

回到[本章總覽](/articles/05/00_introduction)。
