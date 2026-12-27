---
title: 02-6. 回溯法
order: 6
description: 以統一模板產生子集合、組合與排列，處理重複元素，並以 N 皇后與數獨說明搜尋過程中的剪枝
tags:
  - 回溯法
  - 子集合
  - 排列
  - 組合
  - N 皇后
date: '2026-12-06'
draft: false
---

# 回溯法

**回溯法**將解視為一連串的**選擇**：每一步做出選擇並繼續探索，返回時**撤銷**該選擇，再嘗試下一個。整個過程等同於在決策樹上進行 DFS。

```
def backtrack(path, choices):
    if 到達終點:
        記錄 path（要複製！）
        return
    for 每個可以做的選擇 c:
        做選擇：path.append(c)
        backtrack(path, 剩下的選擇)
        撤銷：path.pop()
```

回溯的時間通常是指數級（解的數量本身就是指數級），所以重點是**不重複、不遺漏**，以及**盡早剪枝**。

## 1. 子集合

### 例題 1：[78. Subsets](https://leetcode.com/problems/subsets/)

每個元素「選或不選」。另一種寫法：每一層從 `start` 開始挑**下一個**要放的元素，只往後挑，就不會重複。決策樹上**每個節點**都是一個子集合。

```python
def subsets(nums):
    out, path = [], []

    def backtrack(start):
        out.append(path[:])                  # 每個節點都是一個答案
        for i in range(start, len(nums)):
            path.append(nums[i])
            backtrack(i + 1)                 # 只往後挑
            path.pop()

    backtrack(0)
    return out
```

### 例題 2：[90. Subsets II](https://leetcode.com/problems/subsets-ii/)

有重複元素，答案不能有重複的子集合。**先排序**，同一層裡相同的值只挑第一個：`i > start and nums[i] == nums[i − 1]` 就跳過。

```python
def subsets_with_dup(nums):
    nums = sorted(nums)
    out, path = [], []

    def backtrack(start):
        out.append(path[:])
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue                     # 同一層不重複挑相同的值
            path.append(nums[i])
            backtrack(i + 1)
            path.pop()

    backtrack(0)
    return out
```

「同一層」是重點：在**不同層**挑相同的值是可以的（例如 `[1, 2, 2]` 裡兩個 2 都選）。

## 2. 組合

### 例題 3：[39. Combination Sum](https://leetcode.com/problems/combination-sum/)

`candidates` 互不相同，每個數可以**重複**使用，找出所有和為 `target` 的組合。可以重複用，所以下一層從 `i`（而不是 `i + 1`）開始。**排序後**，當前的數已經超過剩下的目標，後面更大的也不用試了（剪枝）。

```python
def combination_sum(candidates, target):
    cands = sorted(candidates)
    out, path = [], []

    def backtrack(start, remain):
        if remain == 0:
            out.append(path[:])
            return
        for i in range(start, len(cands)):
            if cands[i] > remain:
                break                        # 排序後，後面的更大，直接停
            path.append(cands[i])
            backtrack(i, remain - cands[i])  # 可以重複用，從 i 開始
            path.pop()

    backtrack(0, target)
    return out
```

C++ 版本：

```cpp
void combDfs(const vector<int>& c, int start, int remain, vector<int>& path, vector<vector<int>>& out) {
    if (remain == 0) { out.push_back(path); return; }
    for (int i = start; i < (int)c.size() && c[i] <= remain; i++) {
        path.push_back(c[i]);
        combDfs(c, i, remain - c[i], path, out);
        path.pop_back();
    }
}

vector<vector<int>> combinationSum(vector<int> c, int target) {
    sort(c.begin(), c.end());
    vector<vector<int>> out;
    vector<int> path;
    combDfs(c, 0, target, path, out);
    return out;
}
```

## 3. 排列

### 例題 4：[46. Permutations](https://leetcode.com/problems/permutations/)

列出所有排列。每一層可以選任何**還沒用過**的元素，用 `used` 陣列記錄。

```python
def permute(nums):
    out, path = [], []
    used = [False] * len(nums)

    def backtrack():
        if len(path) == len(nums):
            out.append(path[:])
            return
        for i in range(len(nums)):
            if used[i]:
                continue
            used[i] = True
            path.append(nums[i])
            backtrack()
            path.pop()
            used[i] = False

    backtrack()
    return out
```

### 例題 5：[47. Permutations II](https://leetcode.com/problems/permutations-ii/)

有重複元素。排序後，相同的值**只能依原本的順序使用**：如果 `nums[i] == nums[i − 1]` 而且 `nums[i − 1]` 還沒用（代表它在這一層剛被撤銷），就跳過 `nums[i]`。

```python
def permute_unique(nums):
    nums = sorted(nums)
    out, path = [], []
    used = [False] * len(nums)

    def backtrack():
        if len(path) == len(nums):
            out.append(path[:])
            return
        for i in range(len(nums)):
            if used[i] or (i > 0 and nums[i] == nums[i - 1] and not used[i - 1]):
                continue
            used[i] = True
            path.append(nums[i])
            backtrack()
            path.pop()
            used[i] = False

    backtrack()
    return out
```

## 4. 限制條件與剪枝

### 例題 6：[51. N-Queens](https://leetcode.com/problems/n-queens/)

在 `n × n` 棋盤放 `n` 個皇后，任兩個不能在同一列、同一行、同一條斜線。一列一列放，用三個集合記錄「哪些行、哪些斜線已經被佔用」：同一條 `\` 斜線上 `r − c` 相同，同一條 `/` 斜線上 `r + c` 相同。不合法的位置直接跳過——這就是剪枝。

```python
def solve_n_queens(n):
    out = []
    cols, diag1, diag2 = set(), set(), set()
    placement = []                           # placement[r] = 第 r 列的皇后在哪一行

    def backtrack(r):
        if r == n:
            out.append(['.' * c + 'Q' + '.' * (n - c - 1) for c in placement])
            return
        for c in range(n):
            if c in cols or r - c in diag1 or r + c in diag2:
                continue
            cols.add(c)
            diag1.add(r - c)
            diag2.add(r + c)
            placement.append(c)
            backtrack(r + 1)
            placement.pop()
            cols.remove(c)
            diag1.remove(r - c)
            diag2.remove(r + c)

    backtrack(0)
    return out
```

### 例題 7：[37. Sudoku Solver](https://leetcode.com/problems/sudoku-solver/)

填完數獨（保證唯一解）。依序找空格，試 1～9 中「列、行、九宮格」都還沒出現的數字；某個空格沒有任何數字可填，就回溯。

```python
def solve_sudoku(board):
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    empty = []
    for r in range(9):
        for c in range(9):
            ch = board[r][c]
            if ch == '.':
                empty.append((r, c))
            else:
                rows[r].add(ch)
                cols[c].add(ch)
                boxes[r // 3 * 3 + c // 3].add(ch)

    def backtrack(k):
        if k == len(empty):
            return True
        r, c = empty[k]
        b = r // 3 * 3 + c // 3
        for ch in '123456789':
            if ch in rows[r] or ch in cols[c] or ch in boxes[b]:
                continue
            board[r][c] = ch
            rows[r].add(ch); cols[c].add(ch); boxes[b].add(ch)
            if backtrack(k + 1):
                return True                  # 找到解就停，不撤銷
            rows[r].remove(ch); cols[c].remove(ch); boxes[b].remove(ch)
        board[r][c] = '.'
        return False

    backtrack(0)
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 子集合 | O(n · 2ⁿ) | O(n) |
| 組合 C(n, k) | O(k · C(n, k)) | O(k) |
| 排列 | O(n · n!) | O(n) |
| N 皇后 | O(n!)（上界） | O(n) |

空間不含輸出。剪枝降低實際走訪的節點數，不改變最壞情況的上界。

## 6. 常見錯誤

1. **記錄答案時沒有複製**：`out.append(path)` 讓所有答案共用同一個串列，最後全部變成空的。
2. **忘了撤銷**：`used`、集合、`path` 都要還原。
3. **去重的條件寫錯**：子集合是「同一層」跳過重複；排列是「前一個相同的沒用過」就跳過。
4. **組合題的起點寫錯**：可重複用從 `i` 開始，不可重複從 `i + 1` 開始。
5. **沒有排序就用 `break` 剪枝**：未排序時，後面可能還有更小的數。

## 練習

- [78](https://leetcode.com/problems/subsets/)、[90](https://leetcode.com/problems/subsets-ii/)、[39](https://leetcode.com/problems/combination-sum/)、[46](https://leetcode.com/problems/permutations/)、[47](https://leetcode.com/problems/permutations-ii/)、[51](https://leetcode.com/problems/n-queens/)、[37](https://leetcode.com/problems/sudoku-solver/)（本篇例題）
- [40. Combination Sum II](https://leetcode.com/problems/combination-sum-ii/)：每個數最多用一次，而且有重複
- [79. Word Search](https://leetcode.com/problems/word-search/)：[網格上的回溯](/articles/07/02_backtracking)
- 技巧課程：[子集合](/patterns/bt-subset)、[排列](/patterns/bt-permutation)、[帶限制的搜尋](/patterns/bt-constraint)

下一篇：[02-7 分支定界](/articles/02/07_branch_and_bound)。
