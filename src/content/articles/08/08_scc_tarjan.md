---
title: 08-8. 強連通分量與縮點
order: 8
description: 以 Tarjan 演算法在一次 DFS 內求出所有強連通分量，將圖縮為 DAG，並應用於最少起點與安全節點
tags:
  - graph
  - 強連通分量
  - Tarjan
  - Kosaraju
  - 縮點
date: '2026-12-06'
draft: false
---

# 強連通分量與縮點

無向圖的連通關係是對稱的，有向圖則否，因此需要更嚴格的定義。

**強連通分量（SCC，Strongly Connected Component）**：有向圖中，任兩點皆可**互相**到達的極大節點集合。

- 單一節點可自成一個 SCC。
- 每個節點**恰好屬於一個** SCC，所以 SCC 把節點分成互不重疊的幾組。
- 同一個環上的所有節點必定屬於同一個 SCC。

## 1. 縮點

把每個 SCC 縮成一個「大節點」，原本跨越 SCC 的邊變成大節點之間的邊，得到的新圖**必定是 DAG**。原因：如果縮完之後還有環，環上的幾個大節點裡的所有點就能互相走到，它們應該是同一個 SCC，矛盾。

這是 SCC 最重要的用途：**有環的有向圖很難處理，縮點之後就能套用[拓撲排序](/articles/08/03_topological_sort)和 DAG 上的 DP。**

## 2. Tarjan 演算法

Tarjan 用一次 DFS 找出所有 SCC。每個節點記兩個數字：

- `dfn[u]`：第幾個被 DFS 走到（時間戳）。
- `low[u]`：從 `u` 出發，沿著樹邊走下去、最多再走**一條回到「還在堆疊上」的邊**，能到達的最小 `dfn`。

另外維護一個堆疊，存「已經走到、但還沒確定屬於哪個 SCC」的節點。

處理節點 `u` 的每個鄰居 `v`：

- `v` 還沒走過：遞迴走 `v`，回來後 `low[u] = min(low[u], low[v])`。
- `v` 已經走過，而且**還在堆疊上**：`low[u] = min(low[u], dfn[v])`。（`v` 已經在別的 SCC 裡、不在堆疊上時，忽略這條邊。）

處理完所有鄰居後，如果 `low[u] == dfn[u]`，代表 `u` 沒辦法回到更早的節點，它是一個 SCC 的**根**：把堆疊一路彈出到 `u`，這些節點就是一個 SCC。

<graph-viz data-id="tarjan-scc"></graph-viz>

```python
import sys


def tarjan_scc(graph):
    """graph[u] 是 u 能直接走到的節點。回傳 comp：comp[u] 是 u 所在 SCC 的編號。
    SCC 的編號依「找到的順序」，而 Tarjan 會先找到下游的 SCC，所以編號小的在拓撲順序上比較後面。"""
    n = len(graph)
    dfn = [0] * n                 # 0 表示還沒走過，時間戳從 1 開始
    low = [0] * n
    on_stack = [False] * n
    stack = []
    comp = [-1] * n
    timer = 0
    count = 0
    sys.setrecursionlimit(max(1000, n * 2 + 100))

    def dfs(u):
        nonlocal timer, count
        timer += 1
        dfn[u] = low[u] = timer
        stack.append(u)
        on_stack[u] = True
        for v in graph[u]:
            if dfn[v] == 0:
                dfs(v)
                low[u] = min(low[u], low[v])
            elif on_stack[v]:
                low[u] = min(low[u], dfn[v])
        if low[u] == dfn[u]:      # u 是這個 SCC 的根
            while True:
                x = stack.pop()
                on_stack[x] = False
                comp[x] = count
                if x == u:
                    break
            count += 1

    for s in range(n):
        if dfn[s] == 0:
            dfs(s)
    return comp
```

時間 **O(V + E)**。

C++ 版本：

```cpp
struct TarjanSCC {
    int n, timer = 0, count = 0;
    vector<vector<int>> g;
    vector<int> dfn, low, comp, stk;
    vector<bool> onStack;
    TarjanSCC(const vector<vector<int>>& graph)
        : n(graph.size()), g(graph), dfn(n, 0), low(n, 0), comp(n, -1), onStack(n, false) {
        for (int i = 0; i < n; i++)
            if (!dfn[i]) dfs(i);
    }
    void dfs(int u) {
        dfn[u] = low[u] = ++timer;
        stk.push_back(u);
        onStack[u] = true;
        for (int v : g[u]) {
            if (!dfn[v]) {
                dfs(v);
                low[u] = min(low[u], low[v]);
            } else if (onStack[v]) {
                low[u] = min(low[u], dfn[v]);
            }
        }
        if (low[u] == dfn[u]) {
            while (true) {
                int x = stk.back();
                stk.pop_back();
                onStack[x] = false;
                comp[x] = count;
                if (x == u) break;
            }
            count++;
        }
    }
};
```

### 正確性

- 如果 `u` 的 `low[u] < dfn[u]`，代表 `u` 能走回比它更早被拜訪、而且還沒歸屬的節點，所以 `u` 和那個節點在同一個環上，必定同屬一個 SCC，不能現在就切出去。
- 如果 `low[u] == dfn[u]`，堆疊上從 `u` 到頂端的節點都是 `u` 的後代（`u` 走得到它們），而且整批節點都沒有辦法走到比 `u` 更早、還沒歸屬的節點。堆疊裡的節點必定能走到堆疊上更下面（更早推入）的某個節點，沿著這條鏈最後會回到 `u`，所以它們都能走回 `u`。因此這一批節點彼此互通；而且再也沒有別的節點可以加進來，它們就是一個完整的 SCC。
- **堆疊上的判斷（`on_stack`）不能省**：已經被切成別的 SCC 的節點，雖然 `dfn` 比較小，但它們屬於別的分量，不能用來更新 `low`。

### 順序性質

Tarjan 找到 SCC 的順序，是**縮點後 DAG 的反拓撲順序**：先找到的是沒有出邊走向未處理 SCC 的「下游」。所以 `comp` 編號越小，在拓撲順序上越後面；縮點圖中每條邊 `a → b` 都滿足 `comp[a] > comp[b]`。許多題目利用這個性質，不需要再另外做拓撲排序。

## 3. Kosaraju 演算法

Kosaraju 做兩次 DFS：

1. 對原圖 DFS，依**結束時間**記錄順序。
2. 對**反向圖**，依結束時間由晚到早，每次從一個沒走過的點 DFS，這次能走到的點，就是同一個 SCC。

```python
def kosaraju_scc(n, edges):
    graph = [[] for _ in range(n)]
    rgraph = [[] for _ in range(n)]
    for u, v in edges:
        graph[u].append(v)
        rgraph[v].append(u)

    seen = [False] * n
    order = []

    def dfs1(u):
        seen[u] = True
        for v in graph[u]:
            if not seen[v]:
                dfs1(v)
        order.append(u)

    for s in range(n):
        if not seen[s]:
            dfs1(s)

    comp = [-1] * n
    count = 0

    def dfs2(u):
        comp[u] = count
        for v in rgraph[u]:
            if comp[v] == -1:
                dfs2(v)

    for s in reversed(order):
        if comp[s] == -1:
            dfs2(s)
            count += 1
    return comp
```

兩種都是 O(V + E)。Tarjan 只要一次 DFS、不需要反向圖；Kosaraju 的想法比較好懂。Kosaraju 的 `comp` 編號則是**拓撲順序**（先找到的在上游），和 Tarjan 恰好相反。

## 4. 建立縮點圖

```python
def condensation(graph, comp):
    """回傳 (SCC 數量, 縮點後的邊集合)，不含重複邊與自環。"""
    k = max(comp) + 1 if comp else 0
    edges = set()
    for u, nbrs in enumerate(graph):
        for v in nbrs:
            if comp[u] != comp[v]:
                edges.add((comp[u], comp[v]))
    return k, edges
```

## 5. 例題

### 例題 1：最少要選幾個起點，才能走到所有節點

給一張有向圖，最少要選幾個節點當起點，讓從它們出發能走到圖上**每一個**節點？

縮點之後是 DAG。一個 SCC 如果有別的 SCC 指向它（入度 > 0），就可以從上游走進來，不需要自己當起點；入度為 0 的 SCC 必須有一個起點。所以答案是**縮點圖中入度為 0 的 SCC 數量**。

```python
def min_start_nodes(n, edges):
    graph = [[] for _ in range(n)]
    for u, v in edges:
        graph[u].append(v)
    comp = tarjan_scc(graph)
    k, dag_edges = condensation(graph, comp)
    has_in = [False] * k
    for _, b in dag_edges:
        has_in[b] = True
    return sum(1 for c in range(k) if not has_in[c])
```

### 例題 2：[802. Find Eventual Safe States](https://leetcode.com/problems/find-eventual-safe-states/)

有向圖，`graph[i]` 是 `i` 的出邊。**終點**是沒有出邊的節點。一個節點是**安全**的，如果從它出發的**每一條路徑**最後都會走到終點（不會繞進環裡永遠出不來）。回傳所有安全節點，由小到大。

亦即：**不能走到任何環的節點就是安全的**。用 SCC 的角度：一個節點安全，當且僅當它所在的 SCC 只有它自己（而且沒有自環），並且它的所有鄰居都安全。因為 Tarjan 的編號是反拓撲順序，每條縮點邊都從編號大的指向編號小的，所以**依 `comp` 編號由小到大**處理，處理到某個 SCC 時，它指向的 SCC 已經判斷完了。

```python
def eventual_safe_nodes(graph):
    n = len(graph)
    comp = tarjan_scc(graph)
    k = max(comp) + 1 if n else 0
    size = [0] * k
    for c in comp:
        size[c] += 1
    members = [[] for _ in range(k)]
    for u in range(n):
        members[comp[u]].append(u)

    safe_comp = [False] * k
    for c in range(k):                           # 由小到大：下游先處理
        if size[c] > 1:
            continue                              # 含多個點的 SCC 一定有環，不安全
        u = members[c][0]
        # 如果 u 有自環，檢查到自己時 safe_comp[c] 還是 False，所以自然不安全
        safe_comp[c] = all(safe_comp[comp[v]] for v in graph[u])
    return [u for u in range(n) if safe_comp[comp[u]]]
```

## 6. 適用時機

- 問「哪些點能**互相**走到」、「有環的有向圖要化簡」、「最少加幾條邊讓整張圖強連通」 → SCC。
- 只問「有沒有環」→ 三色 DFS 或[拓撲排序](/articles/08/03_topological_sort)就夠了。
- **無向圖**的類似問題（哪些邊或點一斷圖就分開）是[橋與割點](/articles/08/09_bridges_articulation)，用的也是 Tarjan 的 `low` 想法，但細節不同。

## 7. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| Tarjan | O(V + E) | O(V) |
| Kosaraju | O(V + E) | O(V + E) |
| 建立縮點圖 | O(V + E) | O(V + E) |

## 8. 常見錯誤

1. **`low` 更新時漏了 `on_stack` 判斷**：已經切出去的 SCC 會污染 `low`，分量會被錯誤地合併。
2. **用 `low[v]` 而不是 `dfn[v]` 更新「回邊」**：在 SCC 版本兩者往往不影響答案，但養成用 `dfn[v]` 的習慣，在橋與割點裡才不會出錯。
3. **遞迴太深**：Python 預設遞迴限制約 1000，大圖要提高限制或改成迭代版本；C++ 在極深的圖上也可能爆堆疊。
4. **忘了每個沒走過的點都要當起點跑一次**：圖不一定從一個點就走得完。
5. **混淆 Tarjan 和 Kosaraju 的編號方向**：Tarjan 是反拓撲，Kosaraju 是拓撲，用編號做 DP 前要確認。

## 練習

- [802. Find Eventual Safe States](https://leetcode.com/problems/find-eventual-safe-states/)（本篇例題；也可以用[三色標記](/articles/08/01_dfs_bfs_cycle)做）
- [1192. Critical Connections in a Network](https://leetcode.com/problems/critical-connections-in-a-network/)：下一篇的橋
- [2360. Longest Cycle in a Graph](https://leetcode.com/problems/longest-cycle-in-a-graph/)：每個點最多一條出邊，不用 Tarjan 也能解，可以拿來對照

下一篇：[08-9 橋與割點](/articles/08/09_bridges_articulation)，無向圖中「移除就會斷開」的邊與點。
