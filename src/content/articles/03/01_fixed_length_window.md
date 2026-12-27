---
title: 03-1. 定長滑動視窗
order: 1
description: 視窗長度固定為 k，以增量方式維護總和、計數或最大值；以單調佇列在 O(n) 內求出每個視窗的最大值
tags:
  - 滑動視窗
  - 定長視窗
  - 單調佇列
date: '2026-12-06'
draft: false
---

# 定長滑動視窗

題目限定子陣列或子字串的長度為 `k` 時，適用定長視窗。視窗每右移一格，只發生兩個變化：

1. `nums[right]` **進入**視窗。
2. `nums[right − k]` **離開**視窗。

只要視窗的狀態能「加一個、減一個」地更新，每一步就是 `O(1)`，整體 `O(n)`。

<array-viz data-id="window-fixed"></array-viz>

## 1. 模板

```python
def fixed_window_template(nums, k):
    """回傳每個長度 k 視窗的總和（示範用；實際題目把 s 換成你要維護的狀態）。"""
    out = []
    s = 0
    for right, x in enumerate(nums):
        s += x                          # 1. 進：nums[right] 加入
        left = right - k + 1
        if left < 0:
            continue                    # 視窗還沒滿 k 個
        out.append(s)                   # 2. 視窗 [left, right] 已滿：更新答案
        s -= nums[left]                 # 3. 出：nums[left] 離開，準備下一輪
    return out
```

固定的三步：**進 → （滿了就）更新答案 → 出**。把「出」放在更新答案之後，就不用另外處理第一個視窗。

C++ 版本：

```cpp
vector<long long> windowSums(const vector<int>& nums, int k) {
    vector<long long> out;
    long long s = 0;
    for (int right = 0; right < (int)nums.size(); right++) {
        s += nums[right];
        int left = right - k + 1;
        if (left < 0) continue;
        out.push_back(s);
        s -= nums[left];
    }
    return out;
}
```

## 2. 例題

### 例題 1：[643. Maximum Average Subarray I](https://leetcode.com/problems/maximum-average-subarray-i/)

求長度為 `k` 的連續子陣列的最大平均值。平均值最大，等於總和最大，最後再除以 `k`。

```python
def find_max_average(nums, k):
    return max(fixed_window_template(nums, k)) / k
```

### 例題 2：[1456. Maximum Number of Vowels in a Substring of Given Length](https://leetcode.com/problems/maximum-number-of-vowels-in-a-substring-of-given-length/)

字串 `s` 中，長度為 `k` 的子字串最多有幾個母音？狀態從「總和」換成「母音個數」，進出時各判斷一次。

```python
def max_vowels(s, k):
    vowels = set('aeiou')
    count = best = 0
    for right, ch in enumerate(s):
        count += ch in vowels
        left = right - k + 1
        if left < 0:
            continue
        best = max(best, count)
        count -= s[left] in vowels
    return best
```

### 例題 3：[438. Find All Anagrams in a String](https://leetcode.com/problems/find-all-anagrams-in-a-string/)

找出 `s` 中所有是 `p` 的「字母重排」的子字串起點。視窗長度就是 `len(p)`，狀態是**字母計數**：兩個計數相同，就是字母重排。

為了不要每次都比較 26 個字母，額外維護 `diff`：「計數不一樣的字母有幾種」。字母進出時只會影響那一個字母，`diff == 0` 就代表完全相同。

```python
from collections import Counter


def find_anagrams(s, p):
    k = len(p)
    need = Counter(p)
    have = Counter()
    diff = len(need)                    # 一開始每個需要的字母都還不夠
    out = []

    def change(ch, delta):
        nonlocal diff
        before = have[ch] == need[ch]
        have[ch] += delta
        after = have[ch] == need[ch]
        diff += before - after          # 由「相同」變「不同」加 1，反之減 1

    for right, ch in enumerate(s):
        change(ch, +1)
        left = right - k + 1
        if left < 0:
            continue
        if diff == 0:
            out.append(left)
        change(s[left], -1)
    return out
```

### 例題 4：[1423. Maximum Points You Can Obtain from Cards](https://leetcode.com/problems/maximum-points-you-can-obtain-from-cards/)

一排卡片，每次只能從**最左或最右**拿一張，共拿 `k` 張，求最大總點數。

換個角度：拿走 `k` 張之後，**剩下的是中間一段連續的 `n − k` 張**。總點數 = 全部總和 − 中間那段的和，所以要讓中間那段的和**最小**，這是一個長度 `n − k` 的定長視窗。

```python
def max_score(card_points, k):
    n = len(card_points)
    m = n - k                           # 留在中間的張數
    if m == 0:
        return sum(card_points)
    return sum(card_points) - min(fixed_window_template(card_points, m))
```

「從兩端拿」轉換成「中間留一段」，是很常見的轉換。

## 3. 以單調佇列維護視窗最大值

### 例題 5：[239. Sliding Window Maximum](https://leetcode.com/problems/sliding-window-maximum/)

求每個長度 `k` 視窗的最大值。總和可以「減掉離開的數」，但**最大值不行**：最大值離開之後，新的最大值是誰？

**單調佇列**：用一個雙端佇列存**索引**，讓它們對應的值**由大到小**。

- 新數 `x` 進來時，佇列尾端比 `x` 小（或相等）的數，**以後永遠不可能是最大值**（`x` 比它們大，而且比它們晚離開），直接捨棄。
- 佇列最前面的索引如果已經不在視窗裡，捨棄。
- 佇列最前面就是目前視窗的最大值。

<array-viz data-id="window-max-deque"></array-viz>

```python
from collections import deque


def max_sliding_window(nums, k):
    dq = deque()                        # 存索引，對應的值由大到小
    out = []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()                    # 比 x 小的不可能再當最大值
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()                # 最大值已經離開視窗
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out
```

每個索引最多進佇列一次、出佇列一次，所以整體 **O(n)**。

C++ 版本：

```cpp
vector<int> maxSlidingWindow(const vector<int>& nums, int k) {
    deque<int> dq;
    vector<int> out;
    for (int i = 0; i < (int)nums.size(); i++) {
        while (!dq.empty() && nums[dq.back()] <= nums[i]) dq.pop_back();
        dq.push_back(i);
        if (dq.front() <= i - k) dq.pop_front();
        if (i >= k - 1) out.push_back(nums[dq.front()]);
    }
    return out;
}
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 總和、計數類 | O(n) | O(1) 或 O(字元種類數) |
| 視窗最大值（單調佇列） | O(n) | O(k) |

## 5. 常見錯誤

1. **在視窗還沒滿 `k` 個時就更新答案**：要等 `right ≥ k − 1`。
2. **先「出」再更新答案**：會少算一個數。固定順序：進 → 更新 → 出。
3. **單調佇列存值而不是索引**：無法判斷最大值是否已經離開視窗。
4. **把「從兩端拿」硬寫成兩個指標各自移動**：試試反過來看「中間剩下的一段」。
5. **每次都重新計算整個視窗**：失去視窗的意義，變回 `O(n · k)`。

## 練習

- [643](https://leetcode.com/problems/maximum-average-subarray-i/)、[1456](https://leetcode.com/problems/maximum-number-of-vowels-in-a-substring-of-given-length/)、[438](https://leetcode.com/problems/find-all-anagrams-in-a-string/)、[1423](https://leetcode.com/problems/maximum-points-you-can-obtain-from-cards/)、[239](https://leetcode.com/problems/sliding-window-maximum/)（本篇例題）
- [567. Permutation in String](https://leetcode.com/problems/permutation-in-string/)：和 438 幾乎一樣，只要回傳有沒有
- [1052. Grumpy Bookstore Owner](https://leetcode.com/problems/grumpy-bookstore-owner/)：視窗裡維護「額外多出的滿意人數」
- 技巧課程：[定長視窗](/patterns/fixed-window)、[單調佇列](/patterns/monotone-queue)

下一篇：[03-2 不定長滑動視窗](/articles/03/02_variable_length_window)。
