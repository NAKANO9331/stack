---
title: 01-1. 複雜度分析
order: 1
description: 以大 O 描述執行成本隨輸入規模的成長；涵蓋迴圈、遞迴、均攤與空間複雜度，並說明如何由題目的限制條件推估可行的演算法
tags:
  - 複雜度
  - 大 O
  - 基礎
date: '2026-12-06'
draft: false
---

# 複雜度分析

複雜度描述的是**執行成本隨輸入規模成長的速率**，與特定硬體上的執行時間無關。輸入增加 10 倍時，執行時間可能增加 10 倍、100 倍，也可能幾乎不變。

## 1. 大 O 符號

`O(f(n))` 表示「當 `n` 夠大時，執行步數最多是 `f(n)` 的常數倍」。只保留**成長最快的項**，忽略常數：

- `3n² + 5n + 100` → `O(n²)`
- `2n + log n` → `O(n)`
- `500` → `O(1)`

| 複雜度 | 名稱 | n = 10⁶ 時大約的步數 | 例子 |
|---|---|---|---|
| O(1) | 常數 | 1 | 陣列取值、雜湊表查詢 |
| O(log n) | 對數 | 20 | 二分搜尋 |
| O(n) | 線性 | 10⁶ | 掃一遍陣列 |
| O(n log n) | 線性對數 | 2 × 10⁷ | 排序 |
| O(n²) | 平方 | 10¹² | 兩層迴圈 |
| O(2ⁿ) | 指數 | 天文數字 | 列舉所有子集合 |

## 2. 迴圈的複雜度

**迴圈**：迴圈次數 × 每次的成本。

```python
def sum_all(nums):                      # O(n)
    total = 0
    for x in nums:
        total += x
    return total


def count_equal_pairs(nums):            # O(n²)：內層平均跑 n/2 次
    n = len(nums)
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            if nums[i] == nums[j]:
                count += 1
    return count


def count_halvings(n):                  # O(log n)：每次除以 2
    steps = 0
    while n > 1:
        n //= 2
        steps += 1
    return steps
```

**注意「看起來是一層」的迴圈**：`x in some_list` 是 O(n)、`list.pop(0)` 是 O(n)、字串串接 `s += ch` 在某些語言是 O(n)。所以下面這個是 O(n²)：

```python
def has_duplicate_slow(nums):           # O(n²)：in 對 list 是 O(n)
    seen = []
    for x in nums:
        if x in seen:
            return True
        seen.append(x)
    return False


def has_duplicate(nums):                # O(n)：in 對 set 平均 O(1)
    seen = set()
    for x in nums:
        if x in seen:
            return True
        seen.add(x)
    return False
```

**兩個指標各自走 n 步**：雖然有兩層迴圈的樣子，但總步數是 O(n)（見[滑動視窗](/articles/03/00_introduction)）。看複雜度要數**總共做了幾次**，而不是數有幾層迴圈。

## 3. 遞迴的複雜度

遞迴的成本 = **呼叫次數 × 每次呼叫的成本**。畫出遞迴樹來數：

- 二分搜尋：每次一個子呼叫、規模減半 → 深度 log n → `O(log n)`。
- 合併排序：兩個子呼叫、規模減半、合併 O(n) → 每層總共 O(n)、共 log n 層 → `O(n log n)`。
- 沒加快取的費氏數列：每次兩個子呼叫、規模只減 1 → 呼叫次數約 `2ⁿ` → `O(2ⁿ)`。

一般的公式（主定理）在[分治法](/articles/02/03_divide_and_conquer)。

## 4. 均攤複雜度

有些操作**偶爾很慢、平常很快**。例如動態陣列的 `append`：容量滿了要複製全部（O(n)），但容量是加倍成長的，所以 n 次 `append` 總共只複製不到 2n 次——**平均每次 O(1)**，叫做**均攤 O(1)**。詳見[動態陣列](/articles/01/03_dynamic_array)。

## 5. 空間複雜度

額外用了多少記憶體（不算輸入本身）：

- 幾個變數：O(1)。
- 開一個和輸入一樣大的陣列或集合：O(n)。
- 遞迴：遞迴深度也算空間（每一層都佔一個堆疊框架）。深度 n 的遞迴就是 O(n) 空間。

時間和空間常常可以**互換**：用雜湊表多花 O(n) 空間，換來 O(n) 的時間（見上面的 `has_duplicate`）。

## 6. 由限制條件推估演算法

由題目的輸入規模，可推估所需的時間複雜度（以每秒約 10⁸ 次簡單運算估計，Python 要再保守一些）：

| n 的上限 | 需要的複雜度 |
|---|---|
| ≤ 10 | O(n!) |
| ≤ 20 | O(2ⁿ) |
| ≤ 500 | O(n³) |
| ≤ 5000 | O(n²) |
| ≤ 10⁶ | O(n log n) 或 O(n) |
| 更大 | O(log n) 或 O(1) |

看到 `n ≤ 10⁵`，就知道 O(n²) 必定逾時，要往排序、二分、雙指標、堆積、雜湊表的方向想。

## 7. 常見錯誤

1. **只數迴圈層數**：要數實際的總次數（雙指標是 O(n)、內層呼叫 O(n) 的函式要乘進去）。
2. **忘了內建操作的成本**：`list.insert(0, x)`、`x in list`、`s[a:b]`（切片會複製）都不是 O(1)。
3. **遞迴忘了算空間**：深度 n 的遞迴，空間就是 O(n)。
4. **把均攤 O(1) 當成每次 O(1)**：需要每次都快（例如即時系統）時，均攤不一定夠。

## 練習

- 估算最近撰寫的三段程式碼的時間與空間複雜度。
- [217. Contains Duplicate](https://leetcode.com/problems/contains-duplicate/)：比較 list 和 set 的寫法。
- [1. Two Sum](https://leetcode.com/problems/two-sum/)：從 O(n²) 最佳化到 O(n)。

下一篇：[01-2 基本資料結構：連續儲存與鏈結儲存](/articles/01/02_data_structures)。
