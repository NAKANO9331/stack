---
title: 14-1. 字串操作
order: 1
description: 反轉單字、字母異位詞分組、Z 字形排列、字串轉整數、可還原的編碼與版本號比較
tags:
  - 字串
  - 模擬
  - 雜湊表
date: '2026-12-06'
draft: false
---

# 字串操作

此類問題的重點在於**正確處理規則與邊界**，包括空白、正負號、溢位與空字串。實作前應先列出所有邊界情況。

## 1. 反轉單字

### 例題 1：[151. Reverse Words in a String](https://leetcode.com/problems/reverse-words-in-a-string/)

`"  the sky  is blue "` → `"blue is sky the"`：去掉多餘空白，單字順序反轉。

Python 的 `split()`（不給參數）會自動處理連續空白和頭尾空白：

```python
def reverse_words(s):
    return ' '.join(reversed(s.split()))
```

**原地版本（C++ 可變字串）**：先整個反轉，再把每個單字各自反轉回來，最後壓縮空白。`"the sky"` → `"yks eht"` → `"sky the"`。

```cpp
string reverseWords(string s) {
    reverse(s.begin(), s.end());
    int n = s.size(), w = 0;                      // w：寫入位置
    for (int i = 0; i < n; i++) {
        if (s[i] == ' ') continue;
        if (w) s[w++] = ' ';                       // 單字之間放一個空白
        int start = w;
        while (i < n && s[i] != ' ') s[w++] = s[i++];
        reverse(s.begin() + start, s.begin() + w); // 把這個單字轉回來
    }
    s.resize(w);
    return s;
}
```

## 2. 分組：鍵的設計

### 例題 2：[49. Group Anagrams](https://leetcode.com/problems/group-anagrams/)

把字母異位詞分在同一組。關鍵是**同一組的字串要對應到同一個鍵**：

- 排序後的字串：`"eat"` → `"aet"`，O(k log k)。
- 26 個字母的計數（tuple）：O(k)。

```python
from collections import defaultdict


def group_anagrams(strs):
    groups = defaultdict(list)
    for s in strs:
        cnt = [0] * 26
        for c in s:
            cnt[ord(c) - 97] += 1
        groups[tuple(cnt)].append(s)
    return list(groups.values())
```

### 例題 3：[205. Isomorphic Strings](https://leetcode.com/problems/isomorphic-strings/)

`s` 的字元能不能一對一替換成 `t`？要檢查**兩個方向**：`s → t` 是函數，`t → s` 也是函數。簡潔的寫法：把每個字元換成「它第一次出現的位置」，兩個字串的結果要相同。

```python
def is_isomorphic(s, t):
    return [s.index(c) for c in s] == [t.index(c) for c in t]
```

`s.index(c)` 是 O(n)，整體 O(n²)。O(n) 版本用兩個字典：

```python
def is_isomorphic_fast(s, t):
    if len(s) != len(t):
        return False
    st, ts = {}, {}
    for a, b in zip(s, t):
        if st.setdefault(a, b) != b or ts.setdefault(b, a) != a:
            return False
    return True
```

## 3. 依規則重新排列

### 例題 4：[6. Zigzag Conversion](https://leetcode.com/problems/zigzag-conversion/)

把字串按 Z 字形寫成 `numRows` 列，再一列一列讀出。模擬「目前在哪一列」，碰到第一列或最後一列就轉向。

```python
def convert(s, num_rows):
    if num_rows == 1 or num_rows >= len(s):
        return s
    rows = [[] for _ in range(num_rows)]
    r, step = 0, 1
    for c in s:
        rows[r].append(c)
        if r == 0:
            step = 1
        elif r == num_rows - 1:
            step = -1
        r += step
    return ''.join(''.join(row) for row in rows)
```

## 4. 解析與邊界處理

### 例題 5：[8. String to Integer (atoi)](https://leetcode.com/problems/string-to-integer-atoi/)

規則：跳過開頭空白 → 讀一個可選的 `+`/`-` → 讀連續數字 → 超過 32 位元範圍就夾到邊界。

```python
def my_atoi(s):
    INT_MAX, INT_MIN = 2**31 - 1, -2**31
    i, n = 0, len(s)
    while i < n and s[i] == ' ':
        i += 1
    sign = 1
    if i < n and s[i] in '+-':
        sign = -1 if s[i] == '-' else 1
        i += 1
    num = 0
    while i < n and s[i].isdigit():
        num = num * 10 + int(s[i])
        if num > INT_MAX:                 # 提早停止，避免數字變得很大
            return INT_MAX if sign == 1 else INT_MIN
        i += 1
    return sign * num
```

注意 `num > INT_MAX` 時，負數的情況：`-2147483648` 的 `num = 2147483648 > INT_MAX`，回傳 `INT_MIN` 恰好正確。

C++ 要在乘 10 **之前**檢查溢位：

```cpp
int myAtoi(const string &s) {
    int i = 0, n = s.size(), sign = 1;
    while (i < n && s[i] == ' ') i++;
    if (i < n && (s[i] == '+' || s[i] == '-')) sign = s[i++] == '-' ? -1 : 1;
    int num = 0;
    while (i < n && isdigit((unsigned char)s[i])) {
        int d = s[i++] - '0';
        if (num > (INT_MAX - d) / 10) return sign == 1 ? INT_MAX : INT_MIN;
        num = num * 10 + d;
    }
    return sign * num;
}
```

### 例題 6：[165. Compare Version Numbers](https://leetcode.com/problems/compare-version-numbers/)

`"1.01"` 和 `"1.001"` 相同，`"1.0"` 和 `"1"` 也相同。按 `.` 分割，每段轉成整數，較短的補 0。

```python
from itertools import zip_longest


def compare_version(v1, v2):
    for a, b in zip_longest(v1.split('.'), v2.split('.'), fillvalue='0'):
        x, y = int(a), int(b)
        if x != y:
            return 1 if x > y else -1
    return 0
```

## 5. 可還原的編碼

### 例題 7：[271. Encode and Decode Strings](https://leetcode.com/problems/encode-and-decode-strings/)

把字串陣列編碼成一個字串，之後要能完整還原。字串裡可能出現任何字元，所以**不能用分隔符號**（分隔符號本身可能出現在字串裡）。

做法：每個字串前面寫「長度 + `#`」。解碼時先讀到 `#` 得到長度，再往後取恰好那麼多個字元——字串內容裡的 `#` 不會造成混淆。

```python
def encode(strs):
    return ''.join(f'{len(s)}#{s}' for s in strs)


def decode(data):
    out, i = [], 0
    while i < len(data):
        j = data.index('#', i)
        length = int(data[i:j])
        out.append(data[j + 1:j + 1 + length])
        i = j + 1 + length
    return out
```

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 反轉、排列、解析、編碼、版本比較 | O(n) | O(n) |
| 異位詞分組（n 個長度 L 的字串） | O(nL) | O(nL) |

## 7. 常見錯誤

1. **Python 在迴圈裡 `s += c`**：改用 list + `join`。
2. **`split(' ')` 和 `split()` 不同**：前者遇到連續空白會產生空字串。
3. **atoi 溢位**：C++ 要在運算之前檢查。
4. **同構字串只檢查單方向**：`"ab"` 和 `"aa"` 會誤判。
5. **用分隔符號編碼任意字串**。

## 練習

- [151](https://leetcode.com/problems/reverse-words-in-a-string/)、[49](https://leetcode.com/problems/group-anagrams/)、[205](https://leetcode.com/problems/isomorphic-strings/)、[6](https://leetcode.com/problems/zigzag-conversion/)、[8](https://leetcode.com/problems/string-to-integer-atoi/)、[165](https://leetcode.com/problems/compare-version-numbers/)、[271](https://leetcode.com/problems/encode-and-decode-strings/)（本篇例題）
- [290. Word Pattern](https://leetcode.com/problems/word-pattern/)：205 的單字版
- [68. Text Justification](https://leetcode.com/problems/text-justification/)：純模擬，練習把規則寫對
- 技巧課程：[子字串・集合與雜湊](/patterns/str-hash)

下一篇：[14-2 回文](/articles/14/02_palindrome)。
