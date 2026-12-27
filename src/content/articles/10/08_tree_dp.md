---
title: 10-8. 樹形動態規劃
order: 8
description: 以後序走訪將子樹的結果回傳給父節點；應用於打家劫舍 III、二元樹直徑、最大路徑和、監控二元樹與換根 DP
tags:
  - 動態規劃
  - 樹形 DP
  - 二元樹
  - 換根 DP
date: '2026-12-06'
draft: false
---

# 樹形動態規劃

樹的子樹之間互不重疊，非常適合 DP：

> 每個節點的答案，由它**子節點的答案**組合出來。用後序走訪（先算子節點、再算自己），讓每個節點**回傳**父節點需要的資訊。

設計的關鍵在於**父節點需要子樹提供哪些資訊**。 回傳值常常不只一個數（例如「選這個節點時」和「不選時」兩個答案），而題目真正的答案可能在走訪途中用全域變數更新。

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right
```

## 1. 每個節點回傳兩種狀態

### 例題 1：[337. House Robber III](https://leetcode.com/problems/house-robber-iii/)

房子排成二元樹，不能同時偷直接相連（父子）的兩間，最多偷多少？

每個節點回傳 `(偷這間時子樹的最大值, 不偷這間時子樹的最大值)`：

- 偷：子節點都不能偷，`val + left_skip + right_skip`。
- 不偷：子節點偷或不偷都可以，各取較大的。

```python
def rob_tree(root):
    def dfs(node):
        if not node:
            return 0, 0                      # (偷, 不偷)
        lt, ls = dfs(node.left)
        rt, rs = dfs(node.right)
        take = node.val + ls + rs
        skip = max(lt, ls) + max(rt, rs)
        return take, skip
    return max(dfs(root))
```

C++ 版本：

```cpp
struct TreeNode {
    int val;
    TreeNode *left, *right;
    TreeNode(int v) : val(v), left(nullptr), right(nullptr) {}
};

pair<int, int> robDfs(TreeNode* node) {           // (偷, 不偷)
    if (!node) return {0, 0};
    auto [lt, ls] = robDfs(node->left);
    auto [rt, rs] = robDfs(node->right);
    return {node->val + ls + rs, max(lt, ls) + max(rt, rs)};
}

int robTree(TreeNode* root) {
    auto [take, skip] = robDfs(root);
    return max(take, skip);
}
```

## 2. 回傳向下路徑，於節點合併左右路徑

### 例題 2：[543. Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/)

二元樹中任兩個節點之間最長路徑的邊數。

最長路徑必定有一個「最高點」。以每個節點當最高點時，路徑 = 左邊往下最深 + 右邊往下最深。所以每個節點**回傳**「從它往下最深有幾個節點」，並在它這裡**用全域變數**更新「經過它的路徑」。

```python
def diameter_of_binary_tree(root):
    best = 0

    def depth(node):
        nonlocal best
        if not node:
            return 0
        l, r = depth(node.left), depth(node.right)
        best = max(best, l + r)              # 經過 node 的最長路徑（邊數）
        return 1 + max(l, r)                 # 往上只能帶一條
    depth(root)
    return best
```

### 例題 3：[124. Binary Tree Maximum Path Sum](https://leetcode.com/problems/binary-tree-maximum-path-sum/)

節點值可以是負數，求任一條路徑（至少一個節點）的最大和。同樣的結構，差別是：往下的那一條如果是負的，**不納入**（取 0）。

```python
def max_path_sum(root):
    best = float('-inf')

    def gain(node):
        nonlocal best
        if not node:
            return 0
        l = max(gain(node.left), 0)          # 負的就不接
        r = max(gain(node.right), 0)
        best = max(best, node.val + l + r)
        return node.val + max(l, r)
    gain(root)
    return best
```

這個「**回傳一條，組合兩條**」的模式，是樹上路徑問題的通用寫法。

## 3. 三種狀態

### 例題 4：[968. Binary Tree Cameras](https://leetcode.com/problems/binary-tree-cameras/)

每台攝影機可以監控自己、父節點和子節點。最少要幾台才能監控所有節點？

每個節點回傳三種狀態下子樹的最少攝影機數：

- `a`：這個節點**裝**攝影機。
- `b`：沒裝，但**已經被某個子節點監控**。
- `c`：沒裝、也沒被子節點監控（**等父節點來監控**）；子樹的其他節點都已經被監控。

```python
def min_camera_cover(root):
    INF = float('inf')

    def dfs(node):
        if not node:
            return INF, 0, 0                 # 空節點：不能裝、視為已被監控
        la, lb, lc = dfs(node.left)
        ra, rb, rc = dfs(node.right)
        a = 1 + min(la, lb, lc) + min(ra, rb, rc)                  # 自己裝：子節點怎樣都行
        b = min(la + min(ra, rb), ra + min(la, lb))                # 至少一個子節點裝
        c = lb + rb                                                # 子節點都沒裝，但都已被監控
        return a, b, c

    a, b, _ = dfs(root)
    return min(a, b)                         # 根沒有父節點，不能是 c
```

## 4. 換根 DP

### 例題 5：[834. Sum of Distances in Tree](https://leetcode.com/problems/sum-of-distances-in-tree/)

一棵 `n` 個節點的樹，對每個節點，求它到其他所有節點的距離總和。

每個節點都當根做一次 DFS 是 `O(n²)`。**換根**的想法：

1. 先以 0 為根做一次後序，算出每個子樹的大小 `size[u]`，以及 `ans[0]`（0 到所有點的距離和）。
2. 再做一次前序：從父節點 `p` 移到子節點 `c` 時，`c` 子樹裡的 `size[c]` 個點都近了 1，其他 `n − size[c]` 個點都遠了 1，所以 `ans[c] = ans[p] − size[c] + (n − size[c])`。

```python
def sum_of_distances_in_tree(n, edges):
    graph = [[] for _ in range(n)]
    for a, b in edges:
        graph[a].append(b)
        graph[b].append(a)

    # 迭代式的 DFS 順序（避免遞迴太深）：order 是前序，反過來就是後序
    parent = [-1] * n
    order, stack = [], [0]
    seen = [False] * n
    seen[0] = True
    while stack:
        u = stack.pop()
        order.append(u)
        for v in graph[u]:
            if not seen[v]:
                seen[v] = True
                parent[v] = u
                stack.append(v)

    size = [1] * n
    depth_sum = [0] * n                      # 子樹裡所有點到 u 的距離和
    for u in reversed(order):                # 後序：子節點先算
        p = parent[u]
        if p != -1:
            size[p] += size[u]
            depth_sum[p] += depth_sum[u] + size[u]

    ans = [0] * n
    ans[0] = depth_sum[0]
    for u in order:                          # 前序：父節點先算
        for v in graph[u]:
            if v != parent[u]:
                ans[v] = ans[u] - size[v] + (n - size[v])
    return ans
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 單次後序走訪 | O(n) | O(h) |
| 換根 DP | O(n) | O(n) |

## 6. 常見錯誤

1. **把「回傳給父節點的值」和「題目的答案」混為一談**：直徑、最大路徑和的答案要另外用變數記錄。
2. **路徑和沒有把負的分支捨棄**：會讓答案變小。
3. **監控題的根節點取到「等父節點監控」的狀態**：根沒有父節點。
4. **遞迴太深**：樹可能是一條長鏈；必要時改成[迭代](/articles/06/01_iterative_dfs)。
5. **換根時把 `size` 的意義用錯**：`size[v]` 是以原本的根為準的子樹大小。

## 練習

- [337](https://leetcode.com/problems/house-robber-iii/)、[543](https://leetcode.com/problems/diameter-of-binary-tree/)、[124](https://leetcode.com/problems/binary-tree-maximum-path-sum/)、[968](https://leetcode.com/problems/binary-tree-cameras/)、[834](https://leetcode.com/problems/sum-of-distances-in-tree/)（本篇例題）
- [1245. Tree Diameter](https://leetcode.com/problems/tree-diameter/)：一般樹的直徑
- [310. Minimum Height Trees](https://leetcode.com/problems/minimum-height-trees/)：也可以用換根 DP
- 技巧課程：[樹的 DFS](/patterns/tree-dfs)

下一篇：[10-9 狀態機動態規劃](/articles/10/09_state_machine_dp)。
