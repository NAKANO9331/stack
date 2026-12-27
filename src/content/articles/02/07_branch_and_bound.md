---
title: 02-7. 分支定界
order: 7
description: 對每個搜尋節點估計可達到的最佳值，若不優於目前最佳解則剪除整棵子樹；以 0-1 背包、指派問題與旅行推銷員為例
tags:
  - 分支定界
  - 回溯法
  - 最佳化
  - 背包問題
date: '2026-12-06'
draft: false
---

# 分支定界

[回溯法](/articles/02/06_backtracking)會走訪整棵決策樹。若只需要**最佳解**，許多分支不需要完整走訪：

> 在每個節點估計一個**界限**（bound）：即該子樹可能達到的**最佳值**。若此值不優於**目前的最佳解**，整棵子樹即可剪除。

這就是**分支定界**（branch and bound）。它的效率完全取決於界限的品質：界限越**緊**（越接近真實的最佳值），剪掉的越多；但界限本身也要**算得快**。

界限必須是**樂觀的**（最大化問題要估得**偏高**、最小化問題要估得**偏低**），否則可能把真正的最佳解剪掉。

## 1. 0-1 背包

物品有重量和價值，容量 `W`，求最大價值。決策樹的每一層決定一個物品拿或不拿。

**界限**：把剩下的物品依「價值／重量」由高到低排序，**允許拿分數個**（像切蛋糕），這樣得到的價值必定 ≥ 真正（只能整個拿）的最佳值。這個「分數背包」用貪心就能 `O(n)` 算出來，是一個實用的上界。

```python
def knapsack_branch_and_bound(weights, values, cap):
    items = sorted(zip(weights, values), key=lambda wv: wv[1] / wv[0], reverse=True)
    n = len(items)
    best = 0

    def bound(i, weight, value):
        """從第 i 個物品開始，允許拿分數個，最多能到多少價值（樂觀估計）。"""
        for w, v in items[i:]:
            if weight + w <= cap:
                weight += w
                value += v
            else:
                return value + v * (cap - weight) / w    # 最後一個只拿一部分
        return value

    def dfs(i, weight, value):
        nonlocal best
        best = max(best, value)
        if i == n or bound(i, weight, value) <= best:
            return                                       # 這棵子樹不可能更好，剪掉
        w, v = items[i]
        if weight + w <= cap:
            dfs(i + 1, weight + w, value + v)            # 先試拿（價值高的先試，較快找到好解）
        dfs(i + 1, weight, value)                        # 再試不拿

    dfs(0, 0, 0)
    return best
```

兩個加速的關鍵：

1. **先試比較有希望的分支**（先拿性價比高的），早點找到好的解，`best` 越大，剪得越多。
2. **界限要緊**：分數背包的界限比「把剩下的全部價值加起來」緊許多。

容量很大、物品不多（例如 `n ≤ 40`、容量 10⁹）時，[DP](/articles/10/03_knapsack_01) 的表格放不下，分支定界就很有用。

## 2. 指派問題

`n` 個人、`n` 個工作，`cost[i][j]` 是第 `i` 個人做第 `j` 個工作的成本，每人做一個工作，求最小總成本。

**界限**（最小化，要估偏低）：已經指派的成本 + 每個**還沒指派的人**，從**還沒被選的工作**裡挑他自己最便宜的那個（不管有沒有衝突）。

```python
def assignment_branch_and_bound(cost):
    n = len(cost)
    best = float('inf')
    used = [False] * n

    def lower_bound(person, so_far):
        lb = so_far
        for p in range(person, n):
            lb += min(cost[p][j] for j in range(n) if not used[j])
        return lb

    def dfs(person, so_far):
        nonlocal best
        if person == n:
            best = min(best, so_far)
            return
        if lower_bound(person, so_far) >= best:
            return
        # 先試便宜的工作
        for j in sorted(range(n), key=lambda j: cost[person][j]):
            if not used[j]:
                used[j] = True
                dfs(person + 1, so_far + cost[person][j])
                used[j] = False

    dfs(0, 0)
    return best
```

（指派問題有多項式時間的匈牙利演算法，或用[狀態壓縮 DP](/articles/10/07_bitmask_dp) 在 `O(2ⁿ · n)` 解決；這裡是為了示範分支定界。）

## 3. 旅行推銷員

從城市 0 出發，每個城市拜訪一次再回來，求最短距離。

**界限**：已走的距離 + 對每個「還要離開的城市」（目前所在城市、以及還沒拜訪的城市），加上它到「還可能去的地方」的最短邊。每個城市都還要離開一次，而離開的那條邊至少是這個長度。

```python
def tsp_branch_and_bound(dist):
    n = len(dist)
    if n == 1:
        return 0
    best = float('inf')
    visited = [False] * n
    visited[0] = True

    def lower_bound(cur, so_far):
        remaining = [c for c in range(n) if not visited[c]]
        lb = so_far
        # 目前所在的城市還要離開一次，去某個未拜訪的城市
        lb += min(dist[cur][c] for c in remaining)
        # 每個未拜訪的城市也要離開一次：去另一個未拜訪的城市，或回到 0
        for c in remaining:
            lb += min(dist[c][d] for d in remaining + [0] if d != c)
        return lb

    def dfs(cur, count, so_far):
        nonlocal best
        if count == n:
            best = min(best, so_far + dist[cur][0])
            return
        if lower_bound(cur, so_far) >= best:
            return
        for nxt in sorted(range(n), key=lambda c: dist[cur][c]):
            if not visited[nxt]:
                visited[nxt] = True
                dfs(nxt, count + 1, so_far + dist[cur][nxt])
                visited[nxt] = False

    dfs(0, 1, 0)
    return best
```

## 4. 與其他方法的比較

| | 回溯 | 分支定界 | 動態規劃 |
|---|---|---|---|
| 目標 | 列出所有解／可行解 | 找最佳解 | 找最佳解 |
| 剪枝依據 | 限制條件（不合法就停） | 限制條件＋**界限** | 不剪枝，重複利用子問題 |
| 最壞時間 | 指數 | 指數（但實務上常快許多） | 多項式（狀態數可接受時） |
| 適合 | 需要所有解 | 狀態太多無法 DP，但界限夠緊 | 狀態數可接受 |

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 0-1 背包 | O(2ⁿ) 個節點 | O(n) |
| 指派問題 | O(n!) 個節點 | O(n) |
| 旅行推銷員 | O((n − 1)!) 個節點 | O(n) |

以上為剪枝完全無效時的最壞情況；每個節點另需計算界限的成本。實際效率取決於界限的緊度。

## 6. 常見錯誤

1. **界限不是樂觀的**：最大化問題的上界估低了，會把真正的最佳解剪掉。
2. **用 `<` 和 `<=` 剪枝混淆**：只要不可能**更好**就能剪；若題目要找「所有最佳解」，就不能剪相等的。
3. **沒有先找到一個好的初始解**：`best` 一開始太差，前期幾乎無法剪枝；可以先用貪心求一個解當初始值。
4. **界限的計算本身太慢**：每個節點都花 O(n²) 算界限，反而更慢。

## 練習

- 本篇的三個問題：用暴力或 DP 對照測試，觀察分支定界走過的節點數
- [1066. Campus Bikes II](https://leetcode.com/problems/campus-bikes-ii/)：指派問題（也可以用狀態壓縮 DP）
- [943. Find the Shortest Superstring](https://leetcode.com/problems/find-the-shortest-superstring/)：TSP 的變形

回到[本章總覽](/articles/02/00_algorithm_overview)。
