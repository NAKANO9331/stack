---
title: 06-0. 堆疊、佇列與雙端佇列總覽
order: 0
description: 三種容器在 Python 與 C++ 的用法，以及括號配對、後綴運算式、路徑化簡與字串解碼等「最近者優先處理」的問題
tags:
  - 堆疊
  - 佇列
  - 雙端佇列
  - 基礎概念
date: '2026-12-06'
draft: false
---

# 堆疊、佇列與雙端佇列總覽

三種容器的差異在於放入與取出的位置：

| | 放入 | 取出 | 順序 | 典型用途 |
|---|---|---|---|---|
| 堆疊（Stack） | 頂端 | 頂端 | 後進先出（LIFO） | 括號配對、DFS、復原（undo）、單調堆疊 |
| 佇列（Queue） | 尾端 | 前端 | 先進先出（FIFO） | BFS、排程、緩衝 |
| 雙端佇列（Deque） | 兩端 | 兩端 | 兩者皆可 | 滑動視窗最大值、0-1 BFS |

所有操作都是 **O(1)**。

## 1. Python 與 C++ 的用法

```python
from collections import deque

stack = []
stack.append(1)          # 推入
stack.append(2)
top = stack[-1]          # 看頂端：2
stack.pop()              # 彈出：2

queue = deque()
queue.append(1)          # 從尾端加入
queue.append(2)
front = queue[0]         # 看前端：1
queue.popleft()          # 從前端取出：1（用 list.pop(0) 是 O(n)，不要用）

dq = deque([1, 2, 3])
dq.appendleft(0)         # 兩端都能加入、取出
dq.pop()
```

```cpp
stack<int> st;      st.push(1);   st.top();    st.pop();
queue<int> q;       q.push(1);    q.front();   q.pop();
deque<int> dq;      dq.push_front(0); dq.push_back(1); dq.pop_front(); dq.pop_back();
```

C++ 的 `pop()` 不回傳值，要先用 `top()`／`front()` 拿。對空容器 `top()`／`pop()` 是未定義行為，要先檢查 `empty()`。

## 2. 堆疊的適用情境

**「最近的、還沒處理完的那一個，要最先被處理」**——就是堆疊。

### 例題 1：[20. Valid Parentheses](https://leetcode.com/problems/valid-parentheses/)

字串只含 `()[]{}`，判斷括號是否正確配對、正確巢狀。遇到右括號時，它必須和**最近一個還沒配對的左括號**配對。

```python
def is_valid(s):
    pairs = {')': '(', ']': '[', '}': '{'}
    stack = []
    for ch in s:
        if ch in pairs:
            if not stack or stack[-1] != pairs[ch]:
                return False
            stack.pop()
        else:
            stack.append(ch)
    return not stack                     # 最後不能還有沒配對的左括號
```

### 例題 2：[150. Evaluate Reverse Polish Notation](https://leetcode.com/problems/evaluate-reverse-polish-notation/)

後綴運算式（運算子在運算元後面），例如 `["2","1","+","3","*"]` = `(2 + 1) × 3 = 9`。遇到數字就推入；遇到運算子就彈出兩個數計算，結果推回去。除法要**向零取整**。

```python
def eval_rpn(tokens):
    stack = []
    for tok in tokens:
        if tok in ('+', '-', '*', '/'):
            b = stack.pop()                  # 注意順序：先彈出的是右運算元
            a = stack.pop()
            if tok == '+':
                stack.append(a + b)
            elif tok == '-':
                stack.append(a - b)
            elif tok == '*':
                stack.append(a * b)
            else:
                stack.append(int(a / b))     # 向零取整；Python 的 // 是向下取整，負數會不同
        else:
            stack.append(int(tok))
    return stack[0]
```

### 例題 3：[71. Simplify Path](https://leetcode.com/problems/simplify-path/)

把 Unix 路徑化簡：`.` 是目前目錄、`..` 是上一層、多個 `/` 視為一個。目錄名稱逐層疊上去，遇到 `..` 就退回一層。

```python
def simplify_path(path):
    stack = []
    for part in path.split('/'):
        if part == '..':
            if stack:
                stack.pop()
        elif part and part != '.':
            stack.append(part)
    return '/' + '/'.join(stack)
```

### 例題 4：[394. Decode String](https://leetcode.com/problems/decode-string/)

`3[a2[c]]` → `accaccacc`。遇到 `[` 時，把「目前累積的字串」和「重複次數」推入堆疊，開始累積括號裡面的內容；遇到 `]` 時彈出，把裡面的內容重複後接回外層。

```python
def decode_string(s):
    stack = []                           # 存 (外層已累積的字串, 重複次數)
    cur, num = '', 0
    for ch in s:
        if ch.isdigit():
            num = num * 10 + int(ch)     # 次數可能是多位數
        elif ch == '[':
            stack.append((cur, num))
            cur, num = '', 0
        elif ch == ']':
            outer, k = stack.pop()
            cur = outer + cur * k
        else:
            cur += ch
    return cur
```

## 3. 佇列的適用情境

**「先來的先處理」**，最重要的應用是 [BFS](/articles/08/01_dfs_bfs_cycle)：佇列保證節點依距離由近到遠被處理。其他例子：排程、印表機工作、資料流的緩衝。

### 例題 5：[933. Number of Recent Calls](https://leetcode.com/problems/number-of-recent-calls/)

`ping(t)` 時回傳最近 3000 毫秒內（`[t − 3000, t]`）的請求數。`t` 保證遞增。新的請求加到尾端，過期的從前端移除。

```python
class RecentCounter:
    def __init__(self):
        self.q = deque()

    def ping(self, t):
        self.q.append(t)
        while self.q[0] < t - 3000:
            self.q.popleft()
        return len(self.q)
```

## 4. 本章的地圖

| 問題 | 文章 |
|---|---|
| 把遞迴改成自己管堆疊：樹與圖的迭代走訪 | [06-1 迭代式 DFS](/articles/06/01_iterative_dfs) |
| 每個元素右邊（左邊）第一個比它大／小的是誰 | [06-2 單調堆疊：下一個更大元素](/articles/06/02_next_greater_element) |
| 柱狀圖、矩陣中最大的矩形 | [06-3 單調堆疊：最大矩形](/articles/06/03_rectangle_area) |
| LRU、LFU 快取 | [06-4 LRU 與 LFU 快取設計](/articles/06/04_lru_lfu_design) |
| 最小堆疊、用堆疊做佇列等設計題 | [06-5 堆疊與佇列的設計題](/articles/06/05_design_problems) |

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 單次放入、取出 | O(1) | O(1) |
| 括號配對、後綴運算式、路徑化簡 | O(n) | O(n) |
| 字串解碼 | O(輸出長度) | O(輸出長度) |

## 6. 常見錯誤

1. **用 `list.pop(0)` 當佇列**：每次 O(n)，大量資料會逾時。用 `deque.popleft()`。
2. **對空堆疊 `pop`**：先檢查是不是空的（例如 20 題遇到右括號時）。
3. **運算順序顛倒**：後綴運算式先彈出的是**右**運算元。
4. **Python 的 `//` 對負數向下取整**：題目要求向零取整時用 `int(a / b)`。
5. **多位數字只讀一位**：394 的次數可能是 `10[a]`。

技巧課程：[單調堆疊主題](/patterns/topic/monotonic-stack)。

下一篇：[06-1 迭代式 DFS](/articles/06/01_iterative_dfs)。
