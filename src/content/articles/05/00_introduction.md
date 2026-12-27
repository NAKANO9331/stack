---
title: 05-0. 鏈結串列與樹總覽
order: 0
description: 整理鏈結串列與樹的共通解題方法：虛擬頭節點、快慢指標、遞迴回傳值的設計，以及樹的表示法與本章內容
tags:
  - 鏈結串列
  - 樹
  - 遞迴
  - 基礎概念
date: '2026-12-06'
draft: false
---

# 鏈結串列與樹總覽

鏈結串列的每個節點指向下一個節點，樹的每個節點指向多個子節點。兩者皆為**由節點與指標組成的遞迴結構**：鏈結串列由一個節點與一條較短的鏈結串列組成；樹由一個根與數棵子樹組成。

基本的定義與操作在[第 1 章](/articles/01/05_linked_list_operations)和[樹的入門](/articles/01/08_tree)；本章著重於**解題應用**。

## 1. 鏈結串列的四種基本技巧

| 工具 | 解決什麼 | 例子 |
|---|---|---|
| 虛擬頭節點 | 頭節點可能被刪除或改變 | 刪除節點、合併串列 |
| 快慢指標 | 找中點、找環、找倒數第 k 個 | [03-4](/articles/03/04_same_direction_two_pointers) |
| 反轉 | 從後面往前處理、比較回文 | 反轉串列、回文串列 |
| 先存再改 | 改指標時不要遺失節點 | 所有指標操作 |

## 2. 樹的遞迴設計

寫樹的遞迴時，**不要試圖在腦中追蹤整個遞迴過程**。只要想三件事：

1. **空節點**時回傳什麼？
2. 假設遞迴對**左右子樹**已經回傳了正確答案，如何用它們算出**自己**的答案？
3. 函式要**回傳什麼**給父節點？（有時候和題目要的答案不同，要另外用變數記錄）

例如求樹的節點數：

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def count_nodes(root):
    if not root:
        return 0                                     # 1. 空節點
    return 1 + count_nodes(root.left) + count_nodes(root.right)   # 2. 用子樹的答案組合
```

下面的演示是二元搜尋樹的中序走訪：每個節點都「先相信左子樹會把比自己小的全部輸出完」，再輸出自己，最後交給右子樹。

<graph-viz data-id="bst-inorder"></graph-viz>

## 3. 樹的表示法

題目不一定直接給 `TreeNode`。常見的輸入格式：

| 格式 | 例子 | 轉換 |
|---|---|---|
| 節點物件 | `TreeNode` | — |
| 父節點陣列 | `parent[i]` 是 `i` 的父節點，根是 `−1` | 建出 `children` 串列 |
| 邊列表 | `n` 個點、`n − 1` 條無向邊 | 建鄰接表，從根做 DFS 決定父子 |
| 層序串列 | `[3, 9, 20, None, None, 15, 7]` | 用佇列依序接上左右子節點 |

```python
def children_from_parent(parent):
    """父節點陣列 → 每個節點的子節點串列，以及根。"""
    children = [[] for _ in parent]
    root = -1
    for v, p in enumerate(parent):
        if p == -1:
            root = v
        else:
            children[p].append(v)
    return root, children


def rooted_from_edges(n, edges, root=0):
    """無向邊 → 以 root 為根的父節點陣列（迭代 DFS，避免遞迴太深）。"""
    graph = [[] for _ in range(n)]
    for a, b in edges:
        graph[a].append(b)
        graph[b].append(a)
    parent = [-1] * n
    seen = [False] * n
    seen[root] = True
    stack = [root]
    while stack:
        u = stack.pop()
        for v in graph[u]:
            if not seen[v]:
                seen[v] = True
                parent[v] = u
                stack.append(v)
    return parent
```

## 4. 複雜度

| 操作 | 鏈結串列 | 二元樹（n 個節點、高度 h） |
|---|---|---|
| 走訪全部 | O(n) | O(n) |
| 找某個值 | O(n) | O(n)；BST 是 O(h) |
| 遞迴的額外空間 | — | O(h)：平衡時 O(log n)，退化成鏈時 O(n) |

## 5. 本章的地圖

| 文章 | 內容 |
|---|---|
| [05-1 鏈結串列的典型問題](/articles/05/01_basic_operations) | 去重、相交、回文、排序、k 個一組反轉、複製含隨機指標的串列 |
| [05-2 LRU 與 LFU 的完整實作](/articles/05/02_lru_lfu_cache) | 不靠內建結構的 O(1) 實作與變形 |
| [05-3 跳躍表](/articles/05/03_skip_list) | 用隨機層數做出期望 O(log n) 的有序集合 |
| [05-4 二元樹的典型問題](/articles/05/04_binary_tree) | 層序變形、建樹、最近共同祖先、序列化 |
| [05-5 N 元樹與平衡樹](/articles/05/05_tree) | N 元樹、BST 的進階操作、AVL 樹 |
| [05-6 樹上回溯](/articles/05/06_tree_backtracking) | 根到葉的路徑、路徑和、前綴和 |

技巧課程：[鏈結串列指標](/patterns/list-pointer)、[樹的 DFS](/patterns/tree-dfs)、[樹的 BFS](/patterns/tree-bfs)。

下一篇：[05-1 鏈結串列的典型問題](/articles/05/01_basic_operations)。
