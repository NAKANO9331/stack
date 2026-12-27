---
title: 11-4. 並查集的進階應用
order: 4
description: 以值或行列作為節點建模、以帶權並查集維護元素間的關係，並以離線倒序將刪除轉換為合併
tags:
  - 並查集
  - Union Find
  - 帶權並查集
date: '2026-12-06'
draft: false
---

# 並查集的進階應用

並查集的原理、路徑壓縮、按大小合併，以及基本例題，在[圖論章的並查集](/articles/08/02_union_find)已有完整說明。本篇處理三個進階主題：

1. **建模**：題目未直接提供節點與邊時，如何選擇節點。
2. **帶權並查集**：除了「同不同組」，還要知道兩個元素之間的**關係**（比值、差值）。
3. **離線倒序**：並查集不支援刪除，但可將操作順序反轉，使刪除成為合併。

先準備一個用字典的版本，節點可以是任何可雜湊的值：

```python
class DSU:
    def __init__(self):
        self.parent = {}
        self.size = {}

    def find(self, x):
        if x not in self.parent:
            self.parent[x] = x
            self.size[x] = 1
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:        # 路徑壓縮：沿路都直接指向根
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return True
```

## 1. 建模：節點的選擇

### 例題 1：[128. Longest Consecutive Sequence](https://leetcode.com/problems/longest-consecutive-sequence/)

未排序陣列中，最長的連續整數序列有多長？要求 `O(n)`。

把**數值**當節點：`x` 和 `x + 1` 都存在就合併。答案是最大的組。

```python
def longest_consecutive(nums):
    present = set(nums)
    dsu = DSU()
    for x in present:
        dsu.find(x)
        if x + 1 in present:
            dsu.union(x, x + 1)
    return max((dsu.size[dsu.find(x)] for x in present), default=0)
```

（這題也有不用並查集的 `O(n)` 解：只從「`x − 1` 不存在」的 `x` 開始往上數。）

### 例題 2：[947. Most Stones Removed with Same Row or Column](https://leetcode.com/problems/most-stones-removed-with-same-row-or-column/)

平面上有一些石頭，如果一顆石頭和另一顆**還在的**石頭同列或同行，就可以移除它。最多能移除幾顆？

同一個連通分量（同列或同行相連）最後必定能只剩一顆，所以答案是 `石頭數 − 連通分量數`。建模的技巧：把**列和行當成節點**，每顆石頭 `(r, c)` 就是把「列 r」和「行 c」連起來。行的編號加個偏移量，避免和列混在一起。

```python
def remove_stones(stones):
    dsu = DSU()
    for r, c in stones:
        dsu.union(('row', r), ('col', c))
    roots = {dsu.find(('row', r)) for r, _ in stones}
    return len(stones) - len(roots)
```

### 例題 3：[990. Satisfiability of Equality Equations](https://leetcode.com/problems/satisfiability-of-equality-equations/)

一些形如 `"a==b"`、`"a!=b"` 的式子，能不能同時成立？**先處理所有等式**（合併），再檢查所有不等式（兩邊不能同組）。順序很重要：不等式要在所有等式都合併完之後才能判斷。

```python
def equations_possible(equations):
    dsu = DSU()
    for e in equations:
        if e[1] == '=':
            dsu.union(e[0], e[3])
    return all(dsu.find(e[0]) != dsu.find(e[3]) for e in equations if e[1] == '!')
```

### 例題 4：[1202. Smallest String With Swaps](https://leetcode.com/problems/smallest-string-with-swaps/)

`pairs` 裡的每一對位置可以交換任意多次，求能得到的字典序最小字串。可以互相交換的位置形成連通分量，**同一塊裡的字元可以任意排列**——把每一塊的字元排序後，依位置由小到大放回去。

```python
def smallest_string_with_swaps(s, pairs):
    dsu = DSU()
    for a, b in pairs:
        dsu.union(a, b)
    groups = {}
    for i in range(len(s)):
        groups.setdefault(dsu.find(i), []).append(i)
    out = list(s)
    for idxs in groups.values():
        for i, ch in zip(idxs, sorted(s[i] for i in idxs)):    # idxs 本來就是遞增的
            out[i] = ch
    return ''.join(out)
```

## 2. 帶權並查集

### 例題 5：[399. Evaluate Division](https://leetcode.com/problems/evaluate-division/)

給一些等式 `a / b = k`，回答查詢 `x / y`；算不出來回傳 `-1.0`。

每個節點除了 `parent`，再記 `weight[x]` = `x / parent[x]`。那麼 `x / root` = 沿路權重的乘積。

- **find**：路徑壓縮時，把沿路的權重乘起來，讓 `weight[x]` 直接變成 `x / root`。
- **union(a, b, k)**（`a / b = k`）：設 `ra`、`rb` 是根，已知 `a / ra = wa`、`b / rb = wb`。把 `ra` 接到 `rb` 底下，需要 `ra / rb = (a / wa) / (b / wb) = k × wb / wa`。
- **查詢** `x / y`：同一組時 = `(x / root) / (y / root)`。

```python
def calc_equation(equations, values, queries):
    parent, weight = {}, {}

    def find(x):
        if parent[x] != x:
            root = find(parent[x])
            weight[x] *= weight[parent[x]]   # 先壓縮父節點，再把權重乘上去
            parent[x] = root
        return parent[x]

    for (a, b), k in zip(equations, values):
        for v in (a, b):
            if v not in parent:
                parent[v], weight[v] = v, 1.0
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            weight[ra] = k * weight[b] / weight[a]

    out = []
    for x, y in queries:
        if x not in parent or y not in parent or find(x) != find(y):
            out.append(-1.0)
        else:
            out.append(weight[x] / weight[y])
    return out
```

帶權並查集也常用來處理**差值**（例如「`a` 比 `b` 大 3」），或**奇偶關係**（「`a` 和 `b` 不同組」，權重是 0/1，用 XOR 合併）。

## 3. 離線倒序：將刪除轉換為合併

並查集只能合併、不能拆開。如果題目是「持續**移除**元素，並求何時不再連通」，可以**反向處理**：從最後的狀態開始，逐一**加回去**，第一次連通的那一刻，就是正著看最後一次連通的時間。

### 例題 6：[1970. Last Day Where You Can Still Cross](https://leetcode.com/problems/last-day-where-you-can-still-cross/)

`row × col` 的陸地，第 `i` 天 `cells[i]` 這一格變成水。每天都問：能不能只走陸地，從最上面一列走到最下面一列？求最後一個能走過去的日子。

倒著看：從全部是水開始，從最後一天往前把格子**變回陸地**，用並查集合併相鄰的陸地；加兩個虛擬節點「上方」「下方」，第一列的陸地連到上方、最後一列的連到下方。上方和下方第一次連通的那一天就是答案。

```python
def latest_day_to_cross(row, col, cells):
    dsu = DSU()
    TOP, BOTTOM = 'top', 'bottom'
    land = set()
    for day in range(len(cells) - 1, -1, -1):
        r, c = cells[day][0] - 1, cells[day][1] - 1      # 題目的座標從 1 開始
        land.add((r, c))
        if r == 0:
            dsu.union((r, c), TOP)
        if r == row - 1:
            dsu.union((r, c), BOTTOM)
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (r + dr, c + dc) in land:
                dsu.union((r, c), (r + dr, c + dc))
        if dsu.find(TOP) == dsu.find(BOTTOM):
            return day                       # 第 day 天（從 1 數）這一格還是陸地，再前一天可以走
    return 0
```

回傳 `day` 的原因：題目從第 1 天開始數，第 `d` 天結束時，`cells[0 … d − 1]` 是水、其他是陸地。迴圈裡加回 `cells[day]` 之後，陸地恰好是 `cells[day:]`，也就是**第 `day` 天結束時**的狀態；這時能走過去，`day` 就是最後一個能走的日子。

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 查詢、合併 | 均攤 O(α(n)) | O(n) |
| 離線倒序（q 次操作） | O((n + q) · α(n)) | O(n) |

## 5. 常見錯誤

1. **990 題邊讀邊判斷不等式**：後面的等式可能讓前面的不等式變成矛盾。
2. **947 題列和行的編號混用**：列 1 和行 1 會被當成同一個節點。
3. **帶權並查集壓縮路徑時沒有更新權重**：`weight[x]` 的意義會錯。
4. **帶權合併的方向寫反**：`ra` 接到 `rb` 底下，權重是 `ra / rb`。
5. **想用並查集直接處理刪除**：它不支援，要倒著做。

## 練習

- [128](https://leetcode.com/problems/longest-consecutive-sequence/)、[947](https://leetcode.com/problems/most-stones-removed-with-same-row-or-column/)、[990](https://leetcode.com/problems/satisfiability-of-equality-equations/)、[1202](https://leetcode.com/problems/smallest-string-with-swaps/)、[399](https://leetcode.com/problems/evaluate-division/)、[1970](https://leetcode.com/problems/last-day-where-you-can-still-cross/)（本篇例題）
- [721. Accounts Merge](https://leetcode.com/problems/accounts-merge/)、[684. Redundant Connection](https://leetcode.com/problems/redundant-connection/)：見[圖論章](/articles/08/02_union_find)
- [839. Similar String Groups](https://leetcode.com/problems/similar-string-groups/)：字串當節點
- 技巧課程：[連通分量個數](/patterns/uf-count)、[依組處理](/patterns/uf-group)、[維護組的資訊](/patterns/uf-size)

下一篇：[11-5 字典樹](/articles/11/05_trie)。
