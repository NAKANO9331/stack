---
title: 14-0. 字串基礎與本章路線
order: 0
description: Python 與 C++ 字串的關鍵差異（不可變、拼接成本、字元運算）、字元計數與排序的基本題，以及本章從暴力匹配到 KMP、雜湊、Manacher、AC 自動機的學習路線
tags:
  - 字串
  - 基礎
date: '2026-12-06'
draft: false
---

# 字串基礎與本章路線

字串題的難點通常不是演算法本身，而是：**別在不知不覺中寫出 O(n²)**，以及**選對工具**。這一篇先把語言層面的細節講清楚。

## 1. Python 與 C++ 的差異

| | Python `str` | C++ `std::string` |
| --- | --- | --- |
| 可變？ | **不可變**：每次修改都產生新字串 | 可變：`s[i] = 'x'` O(1) |
| 尾端加一個字元 | `s += c` 可能 O(n)（產生新字串） | `s.push_back(c)` 均攤 O(1) |
| 取子字串 | `s[i:j]` 複製，O(j − i) | `s.substr(i, len)` 複製，O(len) |
| 字元 → 數字 | `ord(c) - ord('a')` | `c - 'a'` |
| 比較 | `s < t` 字典序 | `s < t` 字典序 |

**Python 建構字串的正確方式**：先放進 list，最後 `''.join(...)` 一次。

```python
def build_slow(n):
    s = ''
    for i in range(n):
        s += str(i % 10)          # 每次可能複製整個字串（CPython 有時會優化，但不能依賴）
    return s


def build_fast(n):
    parts = []
    for i in range(n):
        parts.append(str(i % 10))
    return ''.join(parts)
```

**迴圈裡切片**也是常見的隱形 O(n²)：`s[i:] == t` 每次都複製。比較子字串時，優先用索引或 `s.startswith(t, i)`。

```cpp
// C++：用 reserve 避免多次重新配置；string_view 取子字串不複製（C++17）
string buildFast(int n) {
    string s;
    s.reserve(n);
    for (int i = 0; i < n; i++) s.push_back('0' + i % 10);
    return s;
}
```

## 2. 字元計數：最常用的工具

只有小寫字母時，用長度 26 的陣列比雜湊表更快、更簡單。

### 例題 1：[242. Valid Anagram](https://leetcode.com/problems/valid-anagram/)

兩個字串是不是字母重排？計數相同即可。

```python
def is_anagram(s, t):
    if len(s) != len(t):
        return False
    cnt = [0] * 26
    for a, b in zip(s, t):
        cnt[ord(a) - 97] += 1
        cnt[ord(b) - 97] -= 1
    return all(c == 0 for c in cnt)
```

```cpp
bool isAnagram(const string &s, const string &t) {
    if (s.size() != t.size()) return false;
    int cnt[26] = {0};
    for (size_t i = 0; i < s.size(); i++) cnt[s[i] - 'a']++, cnt[t[i] - 'a']--;
    for (int c : cnt)
        if (c) return false;
    return true;
}
```

### 例題 2：[387. First Unique Character in a String](https://leetcode.com/problems/first-unique-character-in-a-string/)

```python
from collections import Counter


def first_uniq_char(s):
    cnt = Counter(s)
    for i, c in enumerate(s):
        if cnt[c] == 1:
            return i
    return -1
```

## 3. 雙指標與反轉

### 例題 3：[344. Reverse String](https://leetcode.com/problems/reverse-string/)

原地反轉一個字元陣列：左右指標交換。

```python
def reverse_string(s):
    i, j = 0, len(s) - 1
    while i < j:
        s[i], s[j] = s[j], s[i]
        i += 1
        j -= 1
```

### 例題 4：[14. Longest Common Prefix](https://leetcode.com/problems/longest-common-prefix/)

所有字串的最長共同前綴。排序後只要比較**第一個和最後一個**：字典序最小和最大的字串的共同前綴，一定也是中間所有字串的前綴。

```python
def longest_common_prefix(strs):
    if not strs:
        return ''
    a, b = min(strs), max(strs)
    i = 0
    while i < len(a) and i < len(b) and a[i] == b[i]:
        i += 1
    return a[:i]
```

## 4. 本章路線

| 篇 | 主題 | 解決什麼 |
| --- | --- | --- |
| [14-1](/articles/14/01_string_manipulation) | 常見操作 | 分割、反轉單字、分組、編碼解碼 |
| [14-2](/articles/14/02_palindrome) | 回文 | 判定、中心擴展、回文 DP |
| [14-3](/articles/14/03_suffix_tree) (*) | 後綴陣列 | 所有子字串的結構：重複、不同子字串 |
| [14-4](/articles/14/04_edit_distance) | 編輯距離 | 兩個字串差多少 |
| [14-5](/articles/14/05_kmp) | KMP | O(n + m) 找子字串 |
| [14-6](/articles/14/06_rabin_karp) (*) | Rabin-Karp | 滾動雜湊找子字串 |
| [14-7](/articles/14/07_boyer_moore) (*) | Boyer-Moore | 實務上最快的單一模式匹配 |
| [14-8](/articles/14/08_z_function) (*) | Z 函數 | 每個位置和開頭的共同前綴 |
| [14-9](/articles/14/09_manacher) (*) | Manacher | O(n) 最長回文 |
| [14-10](/articles/14/10_string_hashing) (*) | 字串雜湊 | O(1) 比較任意兩個子字串 |
| [14-11](/articles/14/11_ac_automation) (*) | AC 自動機 | 同時找很多個模式 |
| [14-12](/articles/14/12_string_compression) (*) | 字串壓縮 | 遊程編碼、解碼巢狀字串 |

**選擇工具**：

- 找一個模式在文字裡出現的位置 → 先用內建（`str.find`），要自己寫就是 KMP 或 Z 函數。
- 比較很多對子字串是否相同 → 字串雜湊。
- 同時找很多個模式 → AC 自動機。
- 回文 → 中心擴展（O(n²) 通常夠），要 O(n) 用 Manacher。

技巧課程：[字串匹配・KMP](/patterns/str-kmp)、[回文・中心擴展](/patterns/str-palindrome)、[子字串・集合與雜湊](/patterns/str-hash)、[前綴樹](/patterns/str-trie)。

下一篇：[14-1 常見字串操作](/articles/14/01_string_manipulation)。
