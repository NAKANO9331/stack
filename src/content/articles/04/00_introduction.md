---
title: 04-0. 二分搜尋總覽
order: 0
description: 二分搜尋的本質是在單調的布林序列中找出第一個真；以左閉右開的單一模板推導所有常見變形，並避免無窮迴圈與差一錯誤
tags:
  - 二分搜尋
  - lower_bound
  - 基礎概念
date: '2026-12-06'
draft: false
---

# 二分搜尋總覽

二分搜尋的錯誤大多來自邊界處理：迴圈條件應為 `lo <= hi` 或 `lo < hi`、更新應為 `hi = mid` 或 `mid − 1`，以及如何避免無窮迴圈。

本篇將所有變形歸結為**同一個問題定義與同一個模板**，以消除這些不一致。

## 1. 本質：尋找第一個為真的位置

考慮一個布林序列，前段全是「假」，後面一段全是「真」：

```
索引:  0  1  2  3  4  5  6
條件:  F  F  F  T  T  T  T
                ↑ 要找的：第一個 T
```

只要條件有這種**單調性**（一旦變真，之後都是真），就能二分：看中間那一個，如果是真，答案在它或它左邊；如果是假，答案在它右邊。每次排除一半，`O(log n)`。

「在排序陣列裡找 target」只是條件為 `nums[i] >= target` 的特例。後面「二分答案」的條件可以是任何單調的判斷，例如「速度 k 能不能在 h 小時內吃完」。

## 2. 模板：左閉右開區間

```python
def first_true(lo, hi, cond):
    """在 [lo, hi) 裡找第一個讓 cond 為真的整數；都不是真就回傳 hi。cond 必須是單調的（假…假真…真）。"""
    while lo < hi:                  # 範圍 [lo, hi) 不是空的
        mid = (lo + hi) // 2        # lo <= mid < hi
        if cond(mid):
            hi = mid                # mid 可能是答案，保留它（右開，所以 hi = mid）
        else:
            lo = mid + 1            # mid 不是答案，連它一起排除
    return lo                       # lo == hi：第一個真的位置
```

<array-viz data-id="binary-lower-bound"></array-viz>

為什麼不會出錯：

- **範圍的意義固定**：答案永遠在 `[lo, hi]` 之間（`hi` 本身代表「都不是真」）。每一步不是 `hi = mid` 就是 `lo = mid + 1`，兩者都保持這個意義。
- **必定會結束**：`mid < hi`，所以 `hi = mid` 必定讓範圍變小；`lo = mid + 1` 也必定變小。不會無窮迴圈。
- **結束時**：`lo == hi`，就是答案。

## 3. 由模板推導常見查詢

排序陣列 `nums`，長度 `n`：

| 要找什麼 | 條件 | 寫法 |
|---|---|---|
| 第一個 `≥ x` 的位置（lower_bound） | `nums[i] >= x` | `first_true(0, n, lambda i: nums[i] >= x)` |
| 第一個 `> x` 的位置（upper_bound） | `nums[i] > x` | `first_true(0, n, lambda i: nums[i] > x)` |
| 最後一個 `≤ x` 的位置 | 第一個 `> x` 的前一格 | `upper_bound − 1`（是 −1 代表不存在） |
| 最後一個 `< x` 的位置 | 第一個 `≥ x` 的前一格 | `lower_bound − 1` |
| `x` 出現幾次 | | `upper_bound − lower_bound` |
| `x` 存不存在 | | `lower_bound < n and nums[lower_bound] == x` |

```python
def lower_bound(nums, x):
    return first_true(0, len(nums), lambda i: nums[i] >= x)


def upper_bound(nums, x):
    return first_true(0, len(nums), lambda i: nums[i] > x)


def count_of(nums, x):
    return upper_bound(nums, x) - lower_bound(nums, x)
```

Python 內建的 `bisect.bisect_left` 就是 lower_bound，`bisect.bisect_right` 就是 upper_bound。C++ 是 `std::lower_bound`、`std::upper_bound`，回傳迭代器。

C++ 版本的模板：

```cpp
// 在 [lo, hi) 找第一個讓 cond 為真的整數，都不是就回傳 hi
template <class F>
long long firstTrue(long long lo, long long hi, F cond) {
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;     // 避免 lo + hi 溢位
        if (cond(mid)) hi = mid;
        else lo = mid + 1;
    }
    return lo;
}
```

## 4. 適用條件

檢查方法：**若答案為 x 時成立，x + 1（或 x − 1）是否也必定成立。** 若是，則具有單調性。

- 排序陣列找值 → 可以。
- 「最小的速度／容量／天數，使得某件事做得到」→ 通常可以（給越多越做得到），這叫**二分答案**。
- 沒有排序的陣列找值 → 不行（除非有其他結構，例如旋轉陣列、山峰）。

## 5. 本章的地圖

| 問題 | 文章 |
|---|---|
| 排序陣列找位置、範圍；旋轉陣列；峰值；二維矩陣 | [04-1 二分搜尋的基本應用](/articles/04/01_basic_search) |
| 「最小化最大值」「最大化最小值」「最小的可行參數」 | [04-2 對答案二分搜尋](/articles/04/02_binary_search_on_answer) |
| 第 k 小、前 k 大、中位數 | [04-3 第 k 個元素](/articles/04/03_kth_element) |

## 6. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 二分搜尋 | O(log n) | O(1) |
| 每次判斷需 O(T) 時 | O(T · log n) | 依判斷函式而定 |

## 7. 常見錯誤

1. **混用兩種模板**：`while lo <= hi` 配 `hi = mid` 會無窮迴圈。選定左閉右開就全部照它寫。
2. **`mid = (lo + hi) // 2` 在 C++ 溢位**：用 `lo + (hi − lo) / 2`。
3. **條件不單調**：二分會回傳一個錯的位置，而且不報錯。
4. **忘了檢查回傳值是不是 `n`**：`lower_bound` 回傳 `n` 代表所有數都比 `x` 小，不能直接取 `nums[n]`。
5. **找「最後一個」時直接改模板**：改成找「第一個不滿足」再減 1，比較不會錯。

技巧課程有互動練習：[lower_bound](/patterns/lower-bound)、[單調判斷](/patterns/monotone-judgment)。

下一篇：[04-1 二分搜尋的基本應用](/articles/04/01_basic_search)。
