---
title: 14-11. AC 自動機與子序列自動機 (*)
order: 11
description: 在字典樹上建立失配指標，以單次掃描匹配多個模式；並以 next 表在 O(1) 內定位下一個字元，加速子序列判斷
tags:
  - 字串
  - AC 自動機
  - Trie
  - 子序列
date: '2026-12-06'
draft: false
---

# AC 自動機與子序列自動機 (*)

## 1. 問題定義：多模式匹配

有 k 個模式（總長 L），要在文字 `t`（長 n）中找出所有模式的所有出現位置。每個模式各做一次 KMP 是 O(k·n + L)。**AC 自動機**（Aho-Corasick）只掃描 `t` 一次：O(n + L + 輸出數量)。

它由兩個部分組成：

- **[Trie](/articles/11/05_trie)**：所有模式放在一棵樹上，共用前綴。
- **KMP 的失配跳轉**：在 Trie 上走不下去時，跳到「目前字串最長的、也在 Trie 裡的真後綴」對應的節點（`fail` 指標）。

<array-viz data-id="ac-automaton"></array-viz>

## 2. 建構

1. 把所有模式插入 Trie，在結尾節點記下模式。
2. **BFS** 計算 `fail`（父節點的 fail 必定比較淺，BFS 保證它已經算好）：節點 `u` 是 `v` 走字元 `c` 得到的，就從 `fail[v]` 開始，沿著 fail 鏈找第一個能走 `c` 的節點 `w`，`fail[u] = w` 走 `c` 的孩子；都找不到就是根。
3. **合併輸出**：`out[u]` 加上 `out[fail[u]]`。例如走到 `"she"` 時，後綴 `"he"` 也是模式。

常見的最佳化是把「走不下去就沿 fail 跳」預先算進轉移表（`goto[v][c]`），掃描時每個字元 O(1)：

```python
from collections import deque


class AhoCorasick:
    def __init__(self, patterns, alphabet='abcdefghijklmnopqrstuvwxyz'):
        self.A = {c: i for i, c in enumerate(alphabet)}
        k = len(alphabet)
        self.go = [[-1] * k]
        self.fail = [0]
        self.out = [[]]                       # out[v]：在 v 結束的模式編號（含 fail 鏈上的）
        for pid, p in enumerate(patterns):
            v = 0
            for ch in p:
                c = self.A[ch]
                if self.go[v][c] == -1:
                    self.go[v][c] = len(self.go)
                    self.go.append([-1] * k)
                    self.fail.append(0)
                    self.out.append([])
                v = self.go[v][c]
            self.out[v].append(pid)
        q = deque()
        for c in range(k):                    # 根的孩子：fail 指向根；不存在的轉移指回根
            u = self.go[0][c]
            if u == -1:
                self.go[0][c] = 0
            else:
                q.append(u)
        while q:
            v = q.popleft()
            self.out[v] = self.out[v] + self.out[self.fail[v]]
            for c in range(k):
                u = self.go[v][c]
                if u == -1:
                    self.go[v][c] = self.go[self.fail[v]][c]     # 直接借用 fail 的轉移
                else:
                    self.fail[u] = self.go[self.fail[v]][c]
                    q.append(u)

    def search(self, text, patterns):
        """回傳 [(起點, 模式編號), ...]。"""
        res, v = [], 0
        for i, ch in enumerate(text):
            v = self.go[v][self.A[ch]]
            for pid in self.out[v]:
                res.append((i - len(patterns[pid]) + 1, pid))
        return res
```

`self.out[v] + self.out[self.fail[v]]` 會複製串列，輸出許多時可能很大；只需要**計數**時改成 `cnt[v] += cnt[fail[v]]` 即可。

```cpp
struct AhoCorasick {
    vector<array<int, 26>> go;
    vector<int> fail, cnt;                    // cnt[v]：在 v 結束的模式數（含 fail 鏈）
    AhoCorasick() : go(1), fail(1, 0), cnt(1, 0) { go[0].fill(-1); }
    void insert(const string &p) {
        int v = 0;
        for (char ch : p) {
            int c = ch - 'a';
            if (go[v][c] == -1) {
                go[v][c] = go.size();
                go.emplace_back();
                go.back().fill(-1);
                fail.push_back(0);
                cnt.push_back(0);
            }
            v = go[v][c];
        }
        cnt[v]++;
    }
    void build() {
        queue<int> q;
        for (int c = 0; c < 26; c++) {
            if (go[0][c] == -1) go[0][c] = 0;
            else q.push(go[0][c]);
        }
        while (!q.empty()) {
            int v = q.front();
            q.pop();
            cnt[v] += cnt[fail[v]];
            for (int c = 0; c < 26; c++) {
                int u = go[v][c];
                if (u == -1) go[v][c] = go[fail[v]][c];
                else fail[u] = go[fail[v]][c], q.push(u);
            }
        }
    }
    long long countOccurrences(const string &t) const {   // 所有模式出現的總次數
        long long total = 0;
        int v = 0;
        for (char ch : t) v = go[v][ch - 'a'], total += cnt[v];
        return total;
    }
};
```

## 3. 例題

### 例題 1：[1032. Stream of Characters](https://leetcode.com/problems/stream-of-characters/)

給一組單字。字元逐一進來，每次問：**目前收到的串流，是否以某個單字結尾**？

AC 自動機恰好就是在追蹤「目前串流的最長後綴，且是某個模式的前綴」。每次查詢 O(1)：

```python
class StreamChecker:
    def __init__(self, words):
        self.ac = AhoCorasick(words)
        self.v = 0

    def query(self, letter):
        self.v = self.ac.go[self.v][self.ac.A[letter]]
        return bool(self.ac.out[self.v])
```

（也可以把單字**反轉**存進 Trie，每次從最新的字元往回走，O(最長單字長度)。）

### 例題 2：數敏感詞出現次數

給 k 個敏感詞和一段文字，總共出現幾次（可以重疊）？就是 C++ 版的 `countOccurrences`。

## 4. 子序列自動機

另一個常見的「自動機」：判斷 `p` 是不是 `t` 的**子序列**（不必連續）。

`nxt[i][c]` = 從位置 `i`（含）往後，字元 `c` **第一次出現**的位置（沒有就是 n）。從後往前 O(26n) 建表。之後檢查 `p` 時，每個字元 O(1) 跳到下一個位置，總共 O(|p|)。

```python
def build_next(t):
    n = len(t)
    nxt = [[n] * 26 for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        nxt[i] = nxt[i + 1][:]
        nxt[i][ord(t[i]) - 97] = i
    return nxt


def is_subsequence_fast(p, nxt):
    n = len(nxt) - 1
    i = 0
    for ch in p:
        j = nxt[i][ord(ch) - 97]
        if j == n:
            return False
        i = j + 1
    return True
```

### 例題 3：[392. Is Subsequence](https://leetcode.com/problems/is-subsequence/)

只問一次時雙指標 O(n) 即可；進階問法「有許多個 `s` 要查」就是子序列自動機的用途。

```python
def is_subsequence(s, t):
    return is_subsequence_fast(s, build_next(t))
```

### 例題 4：[792. Number of Matching Subsequences](https://leetcode.com/problems/number-of-matching-subsequences/)

`words` 中有幾個是 `s` 的子序列？建一次表，每個單字 O(長度)。

```python
def num_matching_subseq(s, words):
    nxt = build_next(s)
    return sum(is_subsequence_fast(w, nxt) for w in words)
```

表的大小是 26(n + 1)；n 很大、記憶體受限時，改成每個字元存位置列表 + 二分搜尋（O(log n) 一步）。

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 建立 AC 自動機（模式總長 M） | O(M · 字元種類數) | O(M · 字元種類數) |
| 掃描文字 | O(n + 輸出數) | O(1) |
| 建立子序列自動機 | O(n · 字元種類數) | O(n · 字元種類數) |
| 單次子序列查詢（長度 L） | O(L) | O(1) |

## 6. 常見錯誤

1. **用 DFS 算 fail**：fail 指向更淺的節點，必須按層（BFS）計算。
2. **沒有合併 fail 鏈上的輸出**：會漏掉是其他模式後綴的模式（`"she"` 裡的 `"he"`）。
3. **根的孩子 fail 設成自己**：應該是根。
4. **子序列自動機跳到 `j` 之後沒有 +1**：同一個字元會被用兩次。

## 練習

- [1032](https://leetcode.com/problems/stream-of-characters/)、[392](https://leetcode.com/problems/is-subsequence/)、[792](https://leetcode.com/problems/number-of-matching-subsequences/)（本篇例題）
- [1408. String Matching in an Array](https://leetcode.com/problems/string-matching-in-an-array/)：用 AC 自動機寫一次
- 技巧課程：[前綴樹](/articles/11/05_trie)、[前綴樹題型](/patterns/str-trie)

下一篇：[14-12 字串壓縮與巢狀解碼](/articles/14/12_string_compression)。
