---
title: 07-2. 網格回溯：搜尋所有走法
order: 2
description: 當同一格可以在不同路徑上重複使用時，「走過」要在回頭時還原；用 Word Search、Word Search II、Unique Paths III 學會選擇、探索、還原
tags:
  - grid
  - 回溯
  - Word Search
  - Trie
date: '2026-12-06'
draft: false
---

# 網格回溯：搜尋所有走法

上一篇的 DFS 有一個共同點：**走過的格子永遠不再回來**，因為我們只問「哪些格子能走到」。

但有些題目問的是**路徑本身**：是否存在一條拼出某個單字的路徑、有幾條不同路徑。同一個格子可以出現在**不同**的路徑裡，只是**同一條路徑**不能重複經過。這時「走過」只對**目前這條路徑**有效，退回來的時候要**還原**，這就是回溯。

## 1. 回溯的三步

```
選擇：標記目前的格子「在路徑上」
探索：往每個方向繼續走
還原：退回來時，取消標記，讓別的路徑可以使用它
```

和連通區域的 DFS 比，唯一的差別就是最後那一步**還原**。

## 2. 例題

### 例題 1：[79. Word Search](https://leetcode.com/problems/word-search/)

`board` 是字母網格，問能不能用**相鄰**的格子拼出 `word`，同一個格子不能重複使用。

從每個格子當起點，往下找下一個字母。走到某格時，暫時把它改成特殊字元（代表「在路徑上」），走完再改回來。

```python
def exist(board, word):
    rows, cols = len(board), len(board[0])

    def dfs(r, c, i):
        if board[r][c] != word[i]:
            return False
        if i == len(word) - 1:
            return True
        saved = board[r][c]
        board[r][c] = '#'                        # 選擇：標記在路徑上
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and dfs(nr, nc, i + 1):
                board[r][c] = saved              # 找到了也要還原，才不會弄壞輸入
                return True
        board[r][c] = saved                      # 還原
        return False

    return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))
```

**剪枝**：如果 `word` 裡某個字母的數量比整張網格還多，一定不可能；另外，如果單字尾端的字母在網格中比開頭的字母少，把單字反過來搜通常更快。這些不影響正確性，只影響速度。

C++ 版本：

```cpp
bool dfs(vector<vector<char>>& board, const string& word, int r, int c, int i) {
    if (board[r][c] != word[i]) return false;
    if (i == (int)word.size() - 1) return true;
    char saved = board[r][c];
    board[r][c] = '#';
    const int dr[4] = {1, -1, 0, 0}, dc[4] = {0, 0, 1, -1};
    bool found = false;
    for (int k = 0; k < 4 && !found; k++) {
        int nr = r + dr[k], nc = c + dc[k];
        if (nr >= 0 && nr < (int)board.size() && nc >= 0 && nc < (int)board[0].size())
            found = dfs(board, word, nr, nc, i + 1);
    }
    board[r][c] = saved;
    return found;
}
bool exist(vector<vector<char>>& board, const string& word) {
    for (int r = 0; r < (int)board.size(); r++)
        for (int c = 0; c < (int)board[0].size(); c++)
            if (dfs(board, word, r, c, 0)) return true;
    return false;
}
```

### 例題 2：[212. Word Search II](https://leetcode.com/problems/word-search-ii/)

給一個單字清單 `words`，找出**所有**能在網格裡拼出來的單字。

如果對每個單字各跑一次上面的搜尋，單字一多就太慢。更好的做法：把所有單字放進一棵 **Trie（字典樹）**，只搜尋**一次**。走到某個格子時，順著 Trie 往下一個字母走：如果 Trie 裡沒有對應的分支，這條路徑不可能拼出任何單字，立刻停止（剪枝）。

```python
def find_words(board, words):
    trie = {}
    for w in words:
        node = trie
        for ch in w:
            node = node.setdefault(ch, {})
        node['$'] = w                              # 單字結尾，順便存下整個單字

    rows, cols = len(board), len(board[0])
    found = []

    def dfs(r, c, node):
        ch = board[r][c]
        nxt = node.get(ch)
        if nxt is None:
            return
        if '$' in nxt:
            found.append(nxt.pop('$'))             # 取出後移除，同一個單字不會重複收集
        board[r][c] = '#'
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] != '#':
                dfs(nr, nc, nxt)
        board[r][c] = ch

    for r in range(rows):
        for c in range(cols):
            dfs(r, c, trie)
    return found
```

### 例題 3：[980. Unique Paths III](https://leetcode.com/problems/unique-paths-iii/)

網格裡 `1` 是起點、`2` 是終點、`0` 是可以走的空格、`-1` 是障礙。問從起點走到終點，**恰好經過每一個空格一次**的路徑有幾條。

回溯時記錄「還剩幾個空格沒走」：走到終點的當下，如果剛好走完所有空格，才算一條。

```python
def unique_paths_iii(grid):
    rows, cols = len(grid), len(grid[0])
    empty, start = 0, None
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 0:
                empty += 1
            elif grid[r][c] == 1:
                start = (r, c)

    def dfs(r, c, remaining):
        if grid[r][c] == 2:
            return 1 if remaining == 0 else 0
        saved = grid[r][c]
        grid[r][c] = -1                              # 走過，暫時當障礙
        total = 0
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != -1:
                total += dfs(nr, nc, remaining - (1 if grid[nr][nc] == 0 else 0))
        grid[r][c] = saved
        return total

    return dfs(start[0], start[1], empty)
```

這題的 `remaining` 只計算 `0` 的空格，終點是 `2`，所以走到終點時必須剛好 `remaining == 0`。

## 3. 連通區域 DFS vs 回溯

| | 連通區域 DFS | 回溯 |
|---|---|---|
| 問什麼 | 哪些格子能走到、有幾塊 | 有沒有路徑、有幾條路徑 |
| 標記 | 走過就**永久**標記 | 只在**目前路徑**上標記，退回要還原 |
| 時間 | O(格子數) | 可能是指數級，要靠剪枝 |

## 4. 常見錯誤

1. **忘了還原標記**：之後的路徑會被誤擋，答案偏小。
2. **在 return 之前沒還原**：找到答案後直接 `return True`，會把輸入留在被改過的狀態；有些題目輸入之後還會用到。
3. **在單字的第一個字母判斷之前就往下走**：先比對字母，再標記、再展開。
4. **Word Search II 沒有移除已找到的單字**：同一個單字會被重複加入答案。
5. **把「所有格子只走一次」寫成 BFS**：BFS 無法表達「目前這條路徑」。

## 練習

- [79. Word Search](https://leetcode.com/problems/word-search/)、[212. Word Search II](https://leetcode.com/problems/word-search-ii/)、[980. Unique Paths III](https://leetcode.com/problems/unique-paths-iii/)（本篇例題）
- [1219. Path with Maximum Gold](https://leetcode.com/problems/path-with-maximum-gold/)：回溯找最大值
- [51. N-Queens](https://leetcode.com/problems/n-queens/)：棋盤回溯的經典題
- 技巧課程：[回溯主題](/patterns/topic/backtracking)

下一篇：[07-3 多源 BFS 與狀態空間](/articles/07/03_multi_source_bfs)，用 BFS 解「最少步數」。
