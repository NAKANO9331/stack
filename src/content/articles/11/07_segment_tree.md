---
title: 11-7. 線段樹進階：懶標記與動態開點
order: 7
description: 以懶標記將區間修改延遲至必要時才下傳，並以動態開點處理大範圍座標；包含區間加值、區間指派與區間最大值
tags:
  - 線段樹
  - 懶標記
  - 動態開點
  - 座標壓縮
date: '2026-12-06'
draft: false
---

# 線段樹進階：懶標記與動態開點

[上一篇](/articles/11/06_fenwick_tree_and_segment_tree)的線段樹支援**單點**修改。如果要「把 `[l, r]` 全部加 `v`」，逐點更新是 `O(n log n)`，太慢。

## 1. 懶標記的原理

修改 `[l, r]` 時，和查詢一樣把它拆成 `O(log n)` 個**完整覆蓋**的節點。對這些節點：

- 直接更新它存的答案（例如區間和 `+= v × 長度`）。
- 在它身上記一個**懶標記**「我的子節點還欠 `+v` 沒加」，**先不往下走**。

之後如果有操作需要進入這個節點的子節點，才把標記**往下推**（push down）給兩個子節點。這樣每次修改和查詢都只碰 `O(log n)` 個節點。

## 2. 區間加值與區間和

```python
class LazySegTree:
    """支援 add(l, r, v)：[l, r] 全部加 v；sum(l, r)：[l, r] 的和。索引從 0 開始、含兩端。"""

    def __init__(self, nums):
        self.n = len(nums)
        self.sum = [0] * (4 * self.n)
        self.lazy = [0] * (4 * self.n)
        if self.n:
            self._build(1, 0, self.n - 1, nums)

    def _build(self, node, lo, hi, nums):
        if lo == hi:
            self.sum[node] = nums[lo]
            return
        mid = (lo + hi) // 2
        self._build(2 * node, lo, mid, nums)
        self._build(2 * node + 1, mid + 1, hi, nums)
        self.sum[node] = self.sum[2 * node] + self.sum[2 * node + 1]

    def _apply(self, node, lo, hi, v):
        self.sum[node] += v * (hi - lo + 1)
        self.lazy[node] += v

    def _push(self, node, lo, hi):
        if self.lazy[node]:
            mid = (lo + hi) // 2
            self._apply(2 * node, lo, mid, self.lazy[node])
            self._apply(2 * node + 1, mid + 1, hi, self.lazy[node])
            self.lazy[node] = 0

    def add(self, l, r, v, node=1, lo=0, hi=None):
        if hi is None:
            hi = self.n - 1
        if r < lo or hi < l:
            return
        if l <= lo and hi <= r:                  # 完整覆蓋：更新並留索引記
            self._apply(node, lo, hi, v)
            return
        self._push(node, lo, hi)                 # 要往下走之前，先把欠的推下去
        mid = (lo + hi) // 2
        self.add(l, r, v, 2 * node, lo, mid)
        self.add(l, r, v, 2 * node + 1, mid + 1, hi)
        self.sum[node] = self.sum[2 * node] + self.sum[2 * node + 1]

    def query(self, l, r, node=1, lo=0, hi=None):
        if hi is None:
            hi = self.n - 1
        if r < lo or hi < l:
            return 0
        if l <= lo and hi <= r:
            return self.sum[node]
        self._push(node, lo, hi)
        mid = (lo + hi) // 2
        return self.query(l, r, 2 * node, lo, mid) + self.query(l, r, 2 * node + 1, mid + 1, hi)
```

C++ 版本：

```cpp
struct LazySeg {
    int n;
    vector<long long> sum, lazy;
    LazySeg(int n) : n(n), sum(4 * n, 0), lazy(4 * n, 0) {}
    void apply(int x, int lo, int hi, long long v) { sum[x] += v * (hi - lo + 1); lazy[x] += v; }
    void push(int x, int lo, int hi) {
        if (!lazy[x]) return;
        int mid = (lo + hi) / 2;
        apply(2 * x, lo, mid, lazy[x]);
        apply(2 * x + 1, mid + 1, hi, lazy[x]);
        lazy[x] = 0;
    }
    void add(int l, int r, long long v, int x, int lo, int hi) {
        if (r < lo || hi < l) return;
        if (l <= lo && hi <= r) { apply(x, lo, hi, v); return; }
        push(x, lo, hi);
        int mid = (lo + hi) / 2;
        add(l, r, v, 2 * x, lo, mid);
        add(l, r, v, 2 * x + 1, mid + 1, hi);
        sum[x] = sum[2 * x] + sum[2 * x + 1];
    }
    long long query(int l, int r, int x, int lo, int hi) {
        if (r < lo || hi < l) return 0;
        if (l <= lo && hi <= r) return sum[x];
        push(x, lo, hi);
        int mid = (lo + hi) / 2;
        return query(l, r, 2 * x, lo, mid) + query(l, r, 2 * x + 1, mid + 1, hi);
    }
    void add(int l, int r, long long v) { add(l, r, v, 1, 0, n - 1); }
    long long query(int l, int r) { return query(l, r, 1, 0, n - 1); }
};
```

## 3. 區間指派與區間最大值

懶標記的框架不變，只換三個地方：節點存什麼、標記代表什麼、`_apply` 如何做。

### 例題 1：[699. Falling Squares](https://leetcode.com/problems/falling-squares/)

方塊依序從上方掉下來，第 `i` 個的左邊在 `left`、邊長 `side`，會落在它覆蓋範圍內**目前最高**的地方。每掉一個，回報目前所有方塊堆積的最大高度。

方塊覆蓋 `[left, left + side)`。操作是：查詢這段的最大高度 `h`，再把這段**全部設成** `h + side`。座標很大，先把所有端點**壓縮**。

```python
class AssignMaxTree:
    """assign(l, r, v)：[l, r] 全部設成 v；query(l, r)：[l, r] 的最大值。"""

    def __init__(self, n):
        self.n = n
        self.mx = [0] * (4 * n)
        self.tag = [None] * (4 * n)              # None 代表沒有待傳的指派

    def _apply(self, node, v):
        self.mx[node] = v
        self.tag[node] = v

    def _push(self, node):
        if self.tag[node] is not None:
            self._apply(2 * node, self.tag[node])
            self._apply(2 * node + 1, self.tag[node])
            self.tag[node] = None

    def assign(self, l, r, v, node=1, lo=0, hi=None):
        hi = self.n - 1 if hi is None else hi
        if r < lo or hi < l:
            return
        if l <= lo and hi <= r:
            self._apply(node, v)
            return
        self._push(node)
        mid = (lo + hi) // 2
        self.assign(l, r, v, 2 * node, lo, mid)
        self.assign(l, r, v, 2 * node + 1, mid + 1, hi)
        self.mx[node] = max(self.mx[2 * node], self.mx[2 * node + 1])

    def query(self, l, r, node=1, lo=0, hi=None):
        hi = self.n - 1 if hi is None else hi
        if r < lo or hi < l:
            return 0
        if l <= lo and hi <= r:
            return self.mx[node]
        self._push(node)
        mid = (lo + hi) // 2
        return max(self.query(l, r, 2 * node, lo, mid), self.query(l, r, 2 * node + 1, mid + 1, hi))


def falling_squares(positions):
    coords = sorted({x for left, side in positions for x in (left, left + side - 1)})
    index = {x: i for i, x in enumerate(coords)}
    tree = AssignMaxTree(len(coords))
    out, best = [], 0
    for left, side in positions:
        l, r = index[left], index[left + side - 1]       # 方塊佔 [left, left + side − 1] 這些整數點
        h = tree.query(l, r) + side
        tree.assign(l, r, h)
        best = max(best, h)
        out.append(best)
    return out
```

用 `left + side − 1` 當右端（閉區間）：兩個方塊只是邊緣相碰（一個的右邊 = 另一個的左邊）時，不會被當成疊在一起。

## 4. 動態開點

如果操作是**線上**逐一來，無法事先知道所有座標，可以只在需要時才建立節點（**動態開點**），節點數是 `O(操作數 × log 值域)`。

### 例題 2：[732. My Calendar III](https://leetcode.com/problems/my-calendar-iii/)

每次預訂 `[start, end)`，回傳目前**同一時間最多有幾個重疊的預訂**。等於：區間 `[start, end − 1]` 全部加 1，查全域最大值。時間範圍到 10⁹。

```python
class MyCalendarThree:
    def __init__(self):
        self.mx = {}                             # 節點編號 → 這段的最大值
        self.lazy = {}                           # 節點編號 → 這段整體加了多少
        self.LO, self.HI = 0, 10**9

    def _add(self, l, r, node, lo, hi):
        if r < lo or hi < l:
            return
        if l <= lo and hi <= r:
            self.mx[node] = self.mx.get(node, 0) + 1
            self.lazy[node] = self.lazy.get(node, 0) + 1
            return
        mid = (lo + hi) // 2
        self._add(l, r, 2 * node, lo, mid)
        self._add(l, r, 2 * node + 1, mid + 1, hi)
        # 不往下推：整段加的值留在 lazy，父節點的最大值 = 自己的 lazy + 子節點的最大值
        self.mx[node] = self.lazy.get(node, 0) + max(self.mx.get(2 * node, 0), self.mx.get(2 * node + 1, 0))

    def book(self, start, end):
        self._add(start, end - 1, 1, self.LO, self.HI)
        return self.mx.get(1, 0)
```

這裡用了另一種技巧：**標記永久化**——標記不往下推，而是在計算父節點時把自己的標記加上去。只查詢全域最大值（根節點）時，這樣最簡單。節點編號 `2·node`、`2·node + 1` 在深度 30 時會很大，但字典只存用到的。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 建立 | O(n) | O(n) |
| 區間修改、區間查詢 | O(log n) | O(log n) |
| 動態開點（座標範圍 C、q 次操作） | 每次 O(log C) | O(q log C) |

## 6. 常見錯誤

1. **往下走之前沒有 push**：子節點的值是過時的。
2. **合併時沒有重新計算父節點**：修改完子節點後要更新自己。
3. **懶標記的「疊加」寫錯**：加值可以相加；指派要直接覆蓋，而且指派會蓋掉之前的加值。
4. **陣列只開 `2n`**：遞迴版的線段樹要開 `4n`。
5. **699 題用 `[left, left + side]` 當閉區間**：邊緣相碰會被誤判為重疊。

## 練習

- [699](https://leetcode.com/problems/falling-squares/)、[732](https://leetcode.com/problems/my-calendar-iii/)（本篇例題）
- [715. Range Module](https://leetcode.com/problems/range-module/)：區間指派（加入／移除）＋區間查詢
- [2569. Handling Sum Queries After Update](https://leetcode.com/problems/handling-sum-queries-after-update/)：區間翻轉＋區間和

下一篇：[11-8 李超線段樹](/articles/11/08_li_chao_segment_tree)。
