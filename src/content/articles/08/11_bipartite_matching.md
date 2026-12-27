---
title: 08-11. 二分圖判定與最大匹配
order: 11
description: 以雙色染色判定二分圖，以匈牙利演算法求最大匹配，並說明最小點覆蓋與最大獨立集
tags:
  - graph
  - 二分圖
  - 匹配
  - 匈牙利演算法
date: '2026-12-06'
draft: false
---

# 二分圖判定與最大匹配

**二分圖**是節點可以分成左右兩組、**每條邊都連接左邊的點和右邊的點**（同一組內部沒有邊）的圖。它出現在兩種情境：

- **分組問題**：判斷是否能將節點分為兩組，使每條限制的兩端位於不同組。
- **配對問題**：兩類對象之間的一對一配對，例如工人與工作、學生與座位。

## 1. 二分圖判定：雙色染色

試著用兩種顏色給節點上色，要求**每條邊的兩端顏色不同**：從一個點開始染成顏色 0，它的鄰居必須是 1，鄰居的鄰居必須是 0……，如果過程中發現某條邊兩端顏色一樣，就不是二分圖。

等價的說法：**一張圖是二分圖，當且僅當它沒有奇數長度的環。** 奇環上顏色必定會 0、1、0、1…… 繞回自己時衝突，偶環則不會。

第一張演示是可以分成兩組的圖；第二張有奇數長度的環（三角形），染色會在某條邊兩端撞色而失敗：

<graph-viz data-id="bipartite-color"></graph-viz>

<graph-viz data-id="bipartite-odd"></graph-viz>

```python
from collections import deque


def is_bipartite(graph):
    """graph[u] 是 u 的鄰居列表（無向）。圖可以不連通。"""
    color = [-1] * len(graph)
    for s in range(len(graph)):
        if color[s] != -1:
            continue
        color[s] = 0
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for v in graph[u]:
                if color[v] == -1:
                    color[v] = color[u] ^ 1     # 染成相反的顏色
                    queue.append(v)
                elif color[v] == color[u]:
                    return False                 # 邊的兩端同色 → 奇環
    return True
```

### 例題 1：[785. Is Graph Bipartite?](https://leetcode.com/problems/is-graph-bipartite/)

就是上面的函式，輸入已經是鄰接表。

### 例題 2：[886. Possible Bipartition](https://leetcode.com/problems/possible-bipartition/)

`n` 個人（編號 `1 … n`），`dislikes` 裡的 `[a, b]` 表示 `a` 和 `b` 不相容，不能分在同一組。判斷是否能分成兩組。將不相容關係視為邊，就是二分圖判定。

```python
def possible_bipartition(n, dislikes):
    graph = [[] for _ in range(n)]
    for a, b in dislikes:
        graph[a - 1].append(b - 1)
        graph[b - 1].append(a - 1)
    return is_bipartite(graph)
```

## 2. 最大匹配

**匹配**是一組沒有共同端點的邊（每個點最多被選到一次）。**最大匹配**是邊數最多的匹配。

在二分圖上，有個相當實用的概念：**增廣路徑（augmenting path）**。給定目前的匹配，一條路徑如果

- 從左邊一個**未匹配**的點出發，
- 交替走「非匹配邊、匹配邊、非匹配邊……」，
- 最後走到右邊一個**未匹配**的點，

那麼把路上的匹配邊與非匹配邊**互換**，匹配的邊數恰好多 1。**如果找不到任何增廣路徑，目前的匹配就是最大的**（Berge 定理）。

匈牙利演算法就是：對左邊每個點，各試一次找增廣路徑。

<graph-viz data-id="hungarian"></graph-viz>

```python
import sys


def max_matching(n_left, n_right, adj):
    """adj[u] 是左邊點 u 能連到的右邊點。回傳 (最大匹配數, match_right)。
    match_right[v] 是右邊點 v 目前配到的左邊點，沒配到是 -1。"""
    match_right = [-1] * n_right
    sys.setrecursionlimit(max(1000, (n_left + n_right) * 2 + 100))

    def try_augment(u, visited):
        for v in adj[u]:
            if visited[v]:
                continue
            visited[v] = True
            # v 還沒人配，或者配給 v 的那個人可以改配別人 → 讓 u 配給 v
            if match_right[v] == -1 or try_augment(match_right[v], visited):
                match_right[v] = u
                return True
        return False

    count = 0
    for u in range(n_left):
        if try_augment(u, [False] * n_right):
            count += 1
    return count, match_right
```

時間 **O(V · E)**：最多做 `V` 次搜尋，每次 `O(E)`。需要更快可以用 Hopcroft-Karp（`O(E√V)`）或下一篇的[最大流](/articles/08/12_max_flow)。

C++ 版本：

```cpp
struct Matching {
    int nl, nr;
    vector<vector<int>> adj;          // adj[u]：左邊點 u 能連到的右邊點
    vector<int> matchRight;
    vector<bool> visited;
    Matching(int nl, int nr, const vector<vector<int>>& adj) : nl(nl), nr(nr), adj(adj), matchRight(nr, -1) {}
    bool tryAugment(int u) {
        for (int v : adj[u]) {
            if (visited[v]) continue;
            visited[v] = true;
            if (matchRight[v] == -1 || tryAugment(matchRight[v])) {
                matchRight[v] = u;
                return true;
            }
        }
        return false;
    }
    int solve() {
        int count = 0;
        for (int u = 0; u < nl; u++) {
            visited.assign(nr, false);
            if (tryAugment(u)) count++;
        }
        return count;
    }
};
```

### 正確性

`try_augment(u)` 是在找一條從 `u` 出發的增廣路徑：想配給 `v`；如果 `v` 已經被別人（`match_right[v]`）佔了，就遞迴地要求那個人改配別的右邊點。`visited` 保證同一次搜尋中每個右邊點最多嘗試一次，所以不會繞圈。找到時，沿著遞迴返回的路徑把匹配邊逐段改掉，恰好就是「互換」。每次成功，匹配邊數加 1，而由 Berge 定理，對左邊每個點試過之後，沒有增廣路徑，匹配就是最大的。

## 3. 匹配的兩個推論

對**二分圖**：

- **König 定理**：最大匹配數 = **最小點覆蓋**的大小（用最少的點，讓每條邊至少有一個端點被選到）。
- 因此：**最大獨立集**（互相沒有邊的最大點集合）的大小 = 總點數 − 最大匹配數。

這兩個結論讓許多看起來不是「配對」的題目，變成匹配問題。

## 4. 例題

### 例題 3：[1820. Maximum Number of Accepted Invitations](https://leetcode.com/problems/maximum-number-of-accepted-invitations/)（會員題）

`m × n` 的矩陣 `grid`，`m` 個男孩、`n` 個女孩，`grid[i][j] == 1` 表示男孩 `i` 可以邀請女孩 `j`。每個男孩最多邀請一個女孩，每個女孩最多接受一個邀請。最多能成功幾個邀請？這就是二分圖最大匹配。

```python
def maximum_invitations(grid):
    m, n = len(grid), len(grid[0])
    adj = [[j for j in range(n) if grid[i][j]] for i in range(m)]
    return max_matching(m, n, adj)[0]
```

### 例題 4：棋盤上最多放幾個骨牌

一個 `n × n` 的棋盤，有些格子被挖掉。每個骨牌佔相鄰的兩格，最多能放幾個？把格子依 `(row + col)` 的奇偶染色（西洋棋盤那種黑白），相鄰的格子必定是不同顏色，所以格子之間的「相鄰」是一張二分圖。一個骨牌就是一條邊，不能重疊就是「每個點最多一次」，所以答案就是最大匹配。

```python
def max_dominoes(n, blocked):
    """blocked 是被挖掉的格子集合 {(r, c), ...}。"""
    black = {}
    white = {}
    for r in range(n):
        for c in range(n):
            if (r, c) in blocked:
                continue
            side = black if (r + c) % 2 == 0 else white
            side[(r, c)] = len(side)
    adj = [[] for _ in range(len(black))]
    for (r, c), i in black.items():
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cell = (r + dr, c + dc)
            if cell in white:
                adj[i].append(white[cell])
    return max_matching(len(black), len(white), adj)[0]
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 二分圖判定 | O(V + E) | O(V) |
| 最大匹配（匈牙利演算法） | O(VE) | O(V) |

## 6. 常見錯誤

1. **只從節點 0 開始染色**：圖可能不連通，每個沒染過的點都要當起點。
2. **把「奇環」記成「有環」**：偶環的圖仍然是二分圖。
3. **每個左邊點的 `visited` 沒有重設**：每次 `try_augment` 前要換一份新的 `visited`。
4. **把一般圖（非二分）拿去用匈牙利**：這個做法只對二分圖正確，一般圖需要開花演算法。
5. **以為最大匹配可由貪心求得**：貪心（看到能配就配）可能錯，需要增廣路徑去「改配」。

## 練習

- [785. Is Graph Bipartite?](https://leetcode.com/problems/is-graph-bipartite/)、[886. Possible Bipartition](https://leetcode.com/problems/possible-bipartition/)（本篇例題）
- [1349. Maximum Students Taking Exam](https://leetcode.com/problems/maximum-students-taking-exam/)：最大獨立集 = 總數 − 最大匹配（也可以用狀態壓縮 DP）
- [1066. Campus Bikes II](https://leetcode.com/problems/campus-bikes-ii/)：帶權匹配，狀態壓縮 DP 的入門

下一篇：[08-12 最大流與最小割](/articles/08/12_max_flow)，匹配只是它的一種特例。
