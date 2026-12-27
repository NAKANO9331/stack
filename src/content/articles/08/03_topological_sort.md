---
title: 08-3. 拓撲排序
order: 3
description: 將具有先後限制的節點排成合法順序；以 Kahn 演算法與 DFS 後序兩種方法實作，並用於偵測有向圖的環
tags:
  - graph
  - 拓撲排序
  - DAG
  - Kahn
date: '2026-12-06'
draft: false
---

# 拓撲排序

「**A 必須在 B 之前完成**」的限制，可表示為有向邊 `A → B`。**拓撲排序**將所有節點排成一列，使**每一條邊都由前面的節點指向後面的節點**。

基本性質：

- **拓撲順序存在，若且唯若圖為 DAG（有向無環圖）。** 有環時不存在合法順序，因此拓撲排序也可用於**偵測有向圖的環**。
- **合法順序通常不唯一。** 彼此沒有限制的節點可以任意排列。
- 常見用途：課程安排、編譯時的相依關係、建置順序、DP 在 DAG 上的計算順序。

## 1. 方法一：Kahn 演算法（BFS）

原理：**沒有未完成前置節點的節點，可以立即處理。**

1. 算出每個節點的**入度**（有幾個節點要排在它前面）。
2. 把入度為 0 的節點全部放進佇列。
3. 取出一個節點，加入結果；並將它指向的每個節點入度減 1。
4. 減到 0 的節點放進佇列，重複第 3 步。

如果最後結果的長度小於節點數，剩下的節點入度永遠不會變 0，代表有環。

<graph-viz data-id="topo-kahn"></graph-viz>

```python
from collections import deque


def topo_sort_kahn(n, edges):
    """edges 裡的 (u, v) 表示 u 必須排在 v 前面。有環時回傳空串列。"""
    graph = [[] for _ in range(n)]
    indeg = [0] * n
    for u, v in edges:
        graph[u].append(v)
        indeg[v] += 1

    queue = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
    return order if len(order) == n else []
```

C++ 版本：

```cpp
vector<int> topoSort(int n, const vector<vector<int>>& edges) {
    vector<vector<int>> graph(n);
    vector<int> indeg(n, 0);
    for (auto& e : edges) {
        graph[e[0]].push_back(e[1]);
        indeg[e[1]]++;
    }
    queue<int> q;
    for (int i = 0; i < n; i++)
        if (indeg[i] == 0) q.push(i);
    vector<int> order;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        order.push_back(u);
        for (int v : graph[u])
            if (--indeg[v] == 0) q.push(v);
    }
    if ((int)order.size() != n) order.clear();   // 有環
    return order;
}
```

**正確性**：入度為 0 的節點沒有任何還沒處理的前置節點，現在放進結果不會違反限制。如果最後卡住：剩下的每個節點入度都 ≥ 1，也就是每個都有一個還沒處理的前置節點在剩下的節點之中；沿著「前置節點」一直往回找，節點有限，必定會繞回去，這就是一個環。

### 變形：逐層處理

Kahn 的佇列如果「逐層」取出，每一層就是「可以同時做」的任務。層數就是最少需要幾輪：

```python
def min_semesters(n, edges):
    """每學期可以修任意多門課，最少幾學期修完？有環回傳 -1。"""
    graph = [[] for _ in range(n)]
    indeg = [0] * n
    for u, v in edges:
        graph[u].append(v)
        indeg[v] += 1

    layer = [i for i in range(n) if indeg[i] == 0]
    rounds = done = 0
    while layer:
        rounds += 1
        done += len(layer)
        nxt = []
        for u in layer:
            for v in graph[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    nxt.append(v)
        layer = nxt
    return rounds if done == n else -1
```

另外，**如果每一步佇列裡都恰好只有一個節點，合法順序就是唯一的**；只要有一步佇列裡超過一個節點，就至少有兩種排法。

## 2. 方法二：反轉 DFS 後序

DFS 走完一個節點的所有後代之後，才把它放進「後序」清單。所以**一個節點必定排在它所有後代的後面**。把後序整個反過來，每個節點就排到它所有後代的前面，正好是拓撲順序。

走的時候用[三色標記](/articles/08/01_dfs_bfs_cycle)判斷：遇到「正在處理中」的節點就是有環。

```python
def topo_sort_dfs(n, edges):
    graph = [[] for _ in range(n)]
    for u, v in edges:
        graph[u].append(v)

    state = [0] * n            # 0 沒走過、1 正在處理、2 處理完
    post = []

    def dfs(u):
        state[u] = 1
        for v in graph[u]:
            if state[v] == 1:
                return False   # 走回正在處理的節點 → 有環
            if state[v] == 0 and not dfs(v):
                return False
        state[u] = 2
        post.append(u)         # 所有後代都處理完了，才放進去
        return True

    for s in range(n):
        if state[s] == 0 and not dfs(s):
            return []
    return post[::-1]
```

## 3. 兩種方法的比較

| | Kahn（BFS） | DFS 後序 |
|---|---|---|
| 思路 | 一直拿走「沒有前置條件」的節點 | 後代先完成，反過來就是順序 |
| 找環 | 結果數量不夠 | 遇到「處理中」的節點 |
| 優點 | 不用遞迴；可以自然算出「逐輪」；容易判斷順序是否唯一 | 程式碼短；在已經要做 DFS 的題目裡同時完成 |
| 要注意 | 要先算入度 | Python 遞迴深度；要反轉 |

沒有特別理由時，**預設用 Kahn**。

## 4. 例題

### 例題 1：[210. Course Schedule II](https://leetcode.com/problems/course-schedule-ii/)（含 [207](https://leetcode.com/problems/course-schedule/)）

有 `numCourses` 門課，`prerequisites` 裡的 `[a, b]` 表示「要先修 `b` 才能修 `a`」。回傳一個可行的修課順序，不可能完成就回傳空陣列。207 只問「能不能修完」，等於問「有沒有環」。

注意邊的方向：`[a, b]` 要換成 `b → a`。

```python
def find_order(num_courses, prerequisites):
    edges = [(b, a) for a, b in prerequisites]
    return topo_sort_kahn(num_courses, edges)


def can_finish(num_courses, prerequisites):
    return len(find_order(num_courses, prerequisites)) == num_courses
```

### 例題 2：[2050. Parallel Courses III](https://leetcode.com/problems/parallel-courses-iii/)

有 `n` 門課（編號 `1 … n`），`relations` 裡的 `[a, b]` 表示 `a` 是 `b` 的先修課，第 `i` 門課要花 `time[i - 1]` 個月。可以同時修任意多門課，只要先修都完成。問最少幾個月全部修完（保證沒有環）。

拓撲順序上做 DP：一門課**最早能開始**的時間，是它所有先修課**完成時間**的最大值；完成時間是開始時間加上課程時間。答案是所有課完成時間的最大值。這是 DAG 上的最長路徑。

```python
def minimum_time(n, relations, time):
    graph = [[] for _ in range(n)]
    indeg = [0] * n
    for a, b in relations:
        graph[a - 1].append(b - 1)
        indeg[b - 1] += 1

    start = [0] * n                    # 最早可以開始的時間
    queue = deque(i for i in range(n) if indeg[i] == 0)
    answer = 0
    while queue:
        u = queue.popleft()
        finish = start[u] + time[u]
        answer = max(answer, finish)
        for v in graph[u]:
            start[v] = max(start[v], finish)
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
    return answer
```

### 例題 3：[269. Alien Dictionary](https://leetcode.com/problems/alien-dictionary/)（會員題）

外星語的字母順序未知，給定一份**已經照外星字典順序排好**的單字清單，推出一種可能的字母順序；矛盾時回傳空字串。

只有**相鄰兩個單字的第一個不同字母**能提供資訊：`"wrt"` 在 `"wrf"` 前面，代表 `t` 在 `f` 前面，也就是邊 `t → f`。把字母當節點、這些先後關係當邊，就是拓撲排序。還有一個陷阱：如果前面的單字是後面單字的**延伸**（例如 `"abc"` 排在 `"ab"` 前面），不可能合法。

```python
def alien_order(words):
    graph = {c: set() for w in words for c in w}
    indeg = {c: 0 for c in graph}
    for a, b in zip(words, words[1:]):
        if len(a) > len(b) and a.startswith(b):
            return ""                  # "abc" 排在 "ab" 前面，矛盾
        for x, y in zip(a, b):
            if x != y:
                if y not in graph[x]:
                    graph[x].add(y)
                    indeg[y] += 1
                break                  # 只有第一個不同的字母有意義

    queue = deque(c for c in graph if indeg[c] == 0)
    out = []
    while queue:
        c = queue.popleft()
        out.append(c)
        for d in graph[c]:
            indeg[d] -= 1
            if indeg[d] == 0:
                queue.append(d)
    return "".join(out) if len(out) == len(graph) else ""
```

### 例題 4：[310. Minimum Height Trees](https://leetcode.com/problems/minimum-height-trees/)（拓撲思想的延伸）

給一棵樹，選哪個節點當根，整棵樹的高度會最小？答案是樹的「中心」，最多兩個。

做法類似 Kahn，只是在無向的樹上**從葉節點往內剝**：每一輪把所有葉節點（度數為 1 的節點）移除，直到剩下 1 或 2 個節點，它們就是中心。

```python
def find_min_height_trees(n, edges):
    if n == 1:
        return [0]
    graph = [set() for _ in range(n)]
    for a, b in edges:
        graph[a].add(b)
        graph[b].add(a)

    leaves = [i for i in range(n) if len(graph[i]) == 1]
    remaining = n
    while remaining > 2:
        remaining -= len(leaves)
        nxt = []
        for leaf in leaves:
            neighbor = graph[leaf].pop()
            graph[neighbor].remove(leaf)
            if len(graph[neighbor]) == 1:
                nxt.append(neighbor)
        leaves = nxt
    return leaves
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| Kahn 演算法 | O(V + E) | O(V + E) |
| DFS 後序 | O(V + E) | O(V + E) |

## 6. 常見錯誤

1. **邊的方向反了**：課程題的 `[a, b]` 是「先 b 後 a」，要建 `b → a`。
2. **忘了檢查有沒有環**：Kahn 結束後要比較結果長度和 `n`。
3. **重複邊讓入度算多**：如果輸入可能出現重複的邊（像外星字典那題），要去重，否則入度永遠減不完。
4. **DFS 版忘了反轉**：後序本身是「後代在前」，要反轉。
5. **以為拓撲順序唯一**：絕大多數題目只要「任一個合法順序」。如果題目要求字典序最小，要把佇列換成最小堆積。

## 練習

- [207. Course Schedule](https://leetcode.com/problems/course-schedule/)、[210. Course Schedule II](https://leetcode.com/problems/course-schedule-ii/)
- [802. Find Eventual Safe States](https://leetcode.com/problems/find-eventual-safe-states/)：反向建圖再做拓撲排序
- [1136. Parallel Courses](https://leetcode.com/problems/parallel-courses/)（會員題）：本篇的「逐輪處理」
- 技巧課程：[拓撲排序](/patterns/topo-sort)

下一篇：[08-4 Dijkstra 演算法](/articles/08/04_dijkstra)，邊開始有權重，問題變成「最短路徑」。
