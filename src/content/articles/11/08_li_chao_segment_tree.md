---
title: 11-8. 李超線段樹
order: 8
description: 支援動態加入直線並查詢指定 x 的最大值；每個節點保留中點處較高的直線，另一條遞迴至單側，並應用於斜率最佳化 DP
tags:
  - 線段樹
  - 李超線段樹
  - 斜率最佳化
  - 動態規劃
date: '2026-12-06'
draft: false
---

# 李超線段樹

**問題**：反覆做兩種操作——

- 加入一條直線 `y = k·x + b`。
- 給一個整數 `x`，問所有已加入的直線在 `x` 的**最大值**。

`x` 的範圍是 `[LO, HI]`。暴力查詢是 `O(直線數)`。李超線段樹（Li Chao Tree）讓兩種操作都是 `O(log(HI − LO))`。

## 1. 演算法原理

在 `x` 範圍上建線段樹，**每個節點最多存一條直線**。加入新直線時，在節點的區間 `[lo, hi]` 上和原本那條比較：

1. 看**中點** `mid`：讓「在中點比較高」的那條留在這個節點。
2. 另一條（在中點比較低的）**只可能**在左半或右半的某一邊比較高（兩條直線最多交叉一次）：看左端點，如果它在左端點較高，就把它往左子樹遞迴；否則往右子樹。

查詢 `x` 時，從根走到 `x` 所在的葉節點，沿路每個節點的直線都算一次，取最大值。正確性：任何一條直線，在它沒被存下的區間裡，都被某條「比它高」的直線蓋過。

```python
class LiChaoTree:
    """查詢最大值。x 是 [lo, hi] 裡的整數。直線用 (k, b) 表示 y = k·x + b。"""

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi
        self.line = {}                           # 節點編號 → 直線（動態開點）

    @staticmethod
    def _f(line, x):
        return line[0] * x + line[1]

    def add(self, k, b):
        new = (k, b)
        node, lo, hi = 1, self.lo, self.hi
        while True:
            cur = self.line.get(node)
            if cur is None:
                self.line[node] = new
                return
            mid = (lo + hi) // 2
            if self._f(new, mid) > self._f(cur, mid):
                self.line[node], new = new, cur  # 中點較高的留下，另一條繼續往下
                cur = self.line[node]
            if lo == hi:
                return
            if self._f(new, lo) > self._f(cur, lo):
                node, hi = 2 * node, mid         # 在左端點較高 → 只可能在左半贏
            elif self._f(new, hi) > self._f(cur, hi):
                node, lo = 2 * node + 1, mid + 1 # 在右端點較高 → 只可能在右半贏
            else:
                return                           # 整段都不比較高，丟掉

    def query(self, x):
        node, lo, hi = 1, self.lo, self.hi
        best = float('-inf')
        while True:
            cur = self.line.get(node)
            if cur is None:
                return best
            best = max(best, self._f(cur, x))
            if lo == hi:
                return best
            mid = (lo + hi) // 2
            if x <= mid:
                node, hi = 2 * node, mid
            else:
                node, lo = 2 * node + 1, mid + 1
```

要查**最小值**：加入 `(−k, −b)`，查詢結果再取負號。

C++ 版本（最大值，固定範圍、陣列實作）：

```cpp
struct LiChao {
    struct Line { long long k, b; long long f(long long x) const { return k * x + b; } };
    long long LO, HI;
    vector<Line> t;
    vector<bool> has;
    LiChao(long long lo, long long hi) : LO(lo), HI(hi), t(4 * (hi - lo + 1)), has(4 * (hi - lo + 1), false) {}
    void add(Line nw, int x, long long lo, long long hi) {
        if (!has[x]) { t[x] = nw; has[x] = true; return; }
        long long mid = lo + (hi - lo) / 2;
        if (nw.f(mid) > t[x].f(mid)) swap(nw, t[x]);
        if (lo == hi) return;
        if (nw.f(lo) > t[x].f(lo)) add(nw, 2 * x, lo, mid);
        else if (nw.f(hi) > t[x].f(hi)) add(nw, 2 * x + 1, mid + 1, hi);
    }
    long long query(long long q, int x, long long lo, long long hi) const {
        if (!has[x]) return LLONG_MIN;
        long long res = t[x].f(q);
        if (lo == hi) return res;
        long long mid = lo + (hi - lo) / 2;
        return max(res, q <= mid ? query(q, 2 * x, lo, mid) : query(q, 2 * x + 1, mid + 1, hi));
    }
    void add(long long k, long long b) { add({k, b}, 1, LO, HI); }
    long long query(long long q) const { return query(q, 1, LO, HI); }
};
```

（`has` 為假時子樹必定也是空的：加入時只有在節點已經有直線時才會往下走。）

## 2. 應用：斜率最佳化 DP

許多 DP 的轉移長這樣：

```
dp[i] = min over j < i of ( dp[j] + a[j] · b[i] + c[j] ) + d[i]
```

固定 `j` 時，括號裡是 `b[i]` 的**一次函數**：斜率 `a[j]`、截距 `dp[j] + c[j]`。所以算完 `dp[j]` 就**加入一條直線**，算 `dp[i]` 時**查詢 `x = b[i]` 的最小值**。`O(n²)` 降成 `O(n log 值域)`。

### 例題：青蛙跳石頭（成本是高度差的平方）

`n` 塊石頭，高度 `h[0] < h[1] < … < h[n − 1]`（嚴格遞增）。青蛙從第 0 塊出發，可以從 `j` 跳到任何 `i > j`，成本是 `(h[i] − h[j])² + C`。到達最後一塊的最小總成本是多少？（這是 AtCoder Educational DP Contest 的 Z 題。）

展開：`dp[i] = min over j (dp[j] + h[j]² − 2·h[j]·h[i]) + h[i]² + C`。對每個 `j`，加入斜率 `−2·h[j]`、截距 `dp[j] + h[j]²` 的直線；查 `x = h[i]` 的最小值。

```python
def frog_min_cost(h, C):
    n = len(h)
    tree = LiChaoTree(min(h), max(h))
    dp = [0] * n
    tree.add(2 * h[0], -(dp[0] + h[0] * h[0]))           # 存成負的，用「最大值」查「最小值」
    for i in range(1, n):
        best = -tree.query(h[i])
        dp[i] = best + h[i] * h[i] + C
        tree.add(2 * h[i], -(dp[i] + h[i] * h[i]))
    return dp[-1]
```

## 3. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 加入直線、查詢 | O(log C) | O(1) |
| 整體儲存（n 條直線） | — | O(n) |

`C` 為 x 的範圍大小；採用動態開點，每條直線最多新增一個節點。

## 4. 常見錯誤

1. **比較用的不是中點**：用中點決定留哪條，另一條才能保證只需要往一邊遞迴。
2. **往下遞迴的方向判斷錯**：要看「被換下來的那條」在左端或右端是否較高。
3. **查最小值直接用最大值的樹**：要把直線取負號。
4. **x 不是整數或範圍很大**：範圍大時用動態開點；非整數時先把所有查詢點壓縮。
5. **整數溢位**（C++）：`k·x` 可能超過 `long long`，先估算範圍。

## 練習

- 本篇的青蛙題（AtCoder EDPC Z「Frog 3」）
- [2945. Find Maximum Non-decreasing Array Length](https://leetcode.com/problems/find-maximum-non-decreasing-array-length/)：進階的 DP 最佳化題（不一定用李超樹）
- 競賽題庫中「Convex Hull Trick」「Li Chao Tree」相關題目

回到[本章總覽](/articles/11/00_introduction)。
