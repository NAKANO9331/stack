---
title: 08-2. 並查集
order: 2
description: 以路徑壓縮與按大小合併維護不相交集合，在近似常數時間內判斷連通性，並用於計算連通分量、找出多餘的邊與合併帳號
tags:
  - graph
  - Union Find
  - 並查集
  - 連通分量
date: '2026-12-06'
draft: false
---

# 並查集

考慮以下問題：`n` 個節點起初互不相連，依序加入邊，並在任意時刻查詢兩個節點是否直接或間接相連。

用 [DFS/BFS](/articles/08/01_dfs_bfs_cycle) 回答每次查詢都需要重新走訪，成本過高。**並查集（Union-Find / Disjoint Set Union）**適用於**只合併、不拆分**的集合，支援兩種操作：

- `find(x)`：回傳 x 所屬集合的代表元素。
- `union(a, b)`：合併 a 與 b 所屬的集合。

兩個元素屬於同一集合，若且唯若 `find` 的結果相同。

## 1. 資料結構：以樹表示集合

每個節點記一個 `parent`，指向「上一層」；根節點的 parent 是自己，根就是這一組的代表。

- `find(x)`：沿著 parent 一直往上走到根。
- `union(a, b)`：找到兩個根，讓其中一個根改成指向另一個根。

只做這樣，最糟的情況會出現：依序合併 `1-2, 2-3, 3-4, …`，樹變成一條長鏈，`find` 要走 O(n) 步。所以需要兩個最佳化。

### 最佳化 1：路徑壓縮

`find` 走的時候同時讓沿途的節點直接指向更高的祖先，下次就不用再走那麼遠。最簡單的寫法是**路徑減半**：每走一步，就把目前節點的 parent 改成祖父。

### 最佳化 2：按大小合併

合併時，**把比較小的樹接到比較大的樹底下**。一個節點的根每改變一次，它所在那組的大小至少變成原來的兩倍，所以樹高最多是 `log₂ n`。

兩個最佳化加起來，每次操作的均攤成本是 **O(α(n))**，α 是反阿克曼函數，實際上不會超過 5，可以當作常數。

## 2. 演示

下面用 8 個節點依序處理 8 條邊。同顏色代表同一組，藍色粗線是「真的併了兩組」，虛線是「這條邊兩端早就同一組，多餘」。

<graph-viz data-id="union-find"></graph-viz>

## 3. 實作

```python
class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))   # 一開始每個人自己一組，自己是根
        self.size = [1] * n            # size[r] 只有在 r 是根時才有意義
        self.count = n                 # 目前有幾組

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # 路徑減半
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False               # 本來就同一組
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra            # 讓 ra 是比較大的那一組
        self.parent[rb] = ra           # 小的接到大的底下
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)
```

`union` 回傳「這次有沒有真的合併」，這個布林值相當實用：回傳 `False` 就代表這條邊會形成環。

C++ 版本：

```cpp
struct UnionFind {
    vector<int> parent, sz;
    int count;
    UnionFind(int n) : parent(n), sz(n, 1), count(n) { iota(parent.begin(), parent.end(), 0); }
    int find(int x) {
        while (parent[x] != x) {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        return x;
    }
    bool unite(int a, int b) {
        a = find(a), b = find(b);
        if (a == b) return false;
        if (sz[a] < sz[b]) swap(a, b);
        parent[b] = a;
        sz[a] += sz[b];
        --count;
        return true;
    }
};
```

## 4. 正確性與複雜度

並查集維護的不變量是：**任何時刻，兩個節點同組，當且僅當它們沿著 parent 能走到同一個根**。

- 一開始每個節點自己是根，成立。
- `union` 只會把一個根接到另一個根底下，兩棵樹合成一棵，原本兩棵樹裡的節點都能走到新的根，不同組的節點不會被連起來。
- 路徑壓縮只是把節點改接到它本來就能走到的祖先，不改變「走到哪個根」。

## 5. 適用時機

- 邊**不斷加入**，並且隨時要問兩點連不連通 → 並查集。
- 只要**最後**的連通分量，不需要中途回答 → [DFS/BFS](/articles/08/01_dfs_bfs_cycle) 一樣好用。
- 需要**移除**邊（刪除）→ 並查集不支援，通常改成「倒著看，把刪除變成加入」。
- [Kruskal 最小生成樹](/articles/08/10_mst)需要用它判斷「這條邊會不會成環」。

## 6. 例題

### 例題 1：[684. Redundant Connection](https://leetcode.com/problems/redundant-connection/)

一棵有 `n` 個節點（編號 `1 … n`）的樹，多加了一條邊變成有環的圖。回傳一條可以移除、讓它變回樹的邊；如果有多個答案，回傳輸入裡**最後出現**的那條。

依序加入每條邊：如果 `union` 回傳 `False`，這條邊兩端本來就連通，加了就成環，它就是答案。因為只有一個環，第一個讓 `union` 失敗的邊，就是環上最晚出現的邊。

```python
def find_redundant_connection(edges):
    uf = UnionFind(len(edges) + 1)     # 節點編號從 1 開始，所以多開一格
    for u, v in edges:
        if not uf.union(u, v):
            return [u, v]
    return []
```

### 例題 2：[721. Accounts Merge](https://leetcode.com/problems/accounts-merge/)

每個帳號是 `[名字, 信箱1, 信箱2, …]`。只要兩個帳號有任何一個相同的信箱，就是同一個人，要合併。輸出每個人的 `[名字, 排序後的所有信箱]`，帳號順序不限。

把「帳號」當成節點：用字典記下每個信箱第一次出現在哪個帳號，之後再遇到同一個信箱，就把兩個帳號 `union`。最後依根把信箱分組。

```python
def accounts_merge(accounts):
    uf = UnionFind(len(accounts))
    owner = {}                         # 信箱 → 第一次看到它的帳號編號
    for i, account in enumerate(accounts):
        for email in account[1:]:
            if email in owner:
                uf.union(i, owner[email])
            else:
                owner[email] = i

    groups = {}
    for email, i in owner.items():
        groups.setdefault(uf.find(i), []).append(email)
    return [[accounts[root][0]] + sorted(emails) for root, emails in groups.items()]
```

注意：同名字的不同帳號，只要沒有共同信箱就**不能**合併，名字不能當作合併依據。

### 例題 3：[1319. Number of Operations to Make Network Connected](https://leetcode.com/problems/number-of-operations-to-make-network-connected/)

`n` 台電腦，用 `connections` 裡的網路線相連。每次操作可以拔掉一條線，改接到別的兩台電腦。最少要幾次操作才能讓全部電腦連通？做不到回傳 `-1`。

- 要把 `n` 台電腦連通，至少要 `n − 1` 條線，線不夠就是 `-1`。
- 線夠的時候，現在有 `c` 個連通分量，需要 `c − 1` 條線把它們接起來。多餘的線（會成環的那些）夠用，所以答案是 `c − 1`。

```python
def make_connected(n, connections):
    if len(connections) < n - 1:
        return -1
    uf = UnionFind(n)
    for a, b in connections:
        uf.union(a, b)
    return uf.count - 1
```

## 7. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| `find`、`union` | 均攤 O(α(n)) | O(1) |
| n 個節點、m 次操作 | O(n + m · α(n)) | O(n) |

`α` 為反阿克曼函數，在實際規模下不超過 4。

## 8. 常見錯誤

1. **比較 `parent[a] == parent[b]`**：必須比較 `find(a) == find(b)`，`parent` 只是「上一層」，不一定是根。
2. **忘記先找根再合併**：`parent[a] = b` 這種直接接上去，會讓原本和 a 同組的人脫離。
3. **`size` 在非根節點上被讀取**：只有根的 `size` 才有意義。
4. **節點編號從 1 開始卻只開 `n` 格**：開 `n + 1` 格。
5. **想用並查集處理「刪邊」**：它做不到，要改用離線倒著處理，或換別的方法。

## 練習

- [547. Number of Provinces](https://leetcode.com/problems/number-of-provinces/)：最直接的連通分量數量
- [399. Evaluate Division](https://leetcode.com/problems/evaluate-division/)：帶權重的並查集（進階）
- [947. Most Stones Removed with Same Row or Column](https://leetcode.com/problems/most-stones-removed-with-same-row-or-column/)：如何把行和列當成節點
- 技巧課程：[連通分量個數](/patterns/uf-count)、[依組處理](/patterns/uf-group)、[維護組的資訊](/patterns/uf-size)

下一篇：[08-3 拓撲排序](/articles/08/03_topological_sort)，處理有方向、有先後順序的圖。
