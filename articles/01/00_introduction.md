---
title: 01-0. 演算法與資料結構：怎麼學、從哪裡開始
order: 0
description: 什麼是資料結構與演算法、為什麼要學、怎麼練習才有效，以及整個網站十五章的學習路線圖
tags:
  - 基礎
  - 入門
  - 學習路線
date: '2026-12-06'
draft: false
---

# 演算法與資料結構：怎麼學、從哪裡開始

- **資料結構**：資料**怎麼存放**，決定了哪些操作快、哪些慢。陣列可以 O(1) 讀第 i 個，但在中間插入要 O(n)；鏈結串列剛好相反。
- **演算法**：解決問題的**明確步驟**。同一個問題，不同的步驟可能差上萬倍的時間。

兩者分不開：演算法的效率，往往取決於它用了什麼資料結構。例如 Dijkstra 用堆、Kruskal 用並查集、滑動視窗最大值用雙端佇列。

## 1. 一個小例子

**問題**：陣列裡有沒有兩個數加起來等於 `target`？

```python
def has_pair_brute(nums, target):
    """試所有數對：O(n²)。"""
    n = len(nums)
    return any(nums[i] + nums[j] == target for i in range(n) for j in range(i + 1, n))


def has_pair_hash(nums, target):
    """用雜湊集合記住看過的數：O(n)。"""
    seen = set()
    for x in nums:
        if target - x in seen:
            return True
        seen.add(x)
    return False
```

`n = 10⁵` 時，第一個要做約 5 × 10⁹ 次比較，第二個只要 10⁵ 次。差別就在於**選對了資料結構**（雜湊集合讓「看過沒」變成 O(1)）。

## 2. 怎麼學才有效

1. **先理解，再記模板**：每個演算法都問自己「它為什麼對？每一步排除了什麼？」理解之後，模板自然記得住。
2. **先寫暴力解**：先求正確，再找重複計算或可以排除的部分來優化。暴力解也是檢查優化解的工具（見[暴力法](/articles/02/02_brute_force)）。
3. **畫圖、手動模擬**：拿一個小例子一步一步走。這個網站的很多文章都有**互動演示**，可以逐步播放。
4. **同類題一起練**：一個主題連續做 3～5 題，比東做一題西做一題有效。
5. **整理錯誤**：記下自己犯過的錯（差一錯誤、忘了邊界、狀態定義不清），每篇文章最後的「常見錯誤」就是這樣來的。

## 3. 學習路線

| 階段 | 章節 | 你會學到 |
|---|---|---|
| 基礎 | [01 資料結構入門](/articles/01/01_complexity)、[02 演算法策略](/articles/02/00_algorithm_overview) | 複雜度、陣列、雜湊表、鏈結串列、堆疊與佇列、樹、圖；暴力、分治、DP、貪心、回溯 |
| 陣列技巧 | [03 滑動視窗與雙指標](/articles/03/00_introduction)、[04 二分搜尋](/articles/04/00_introduction) | 把 O(n²) 降到 O(n)、O(log n) 的常用手法 |
| 線性結構 | [05 鏈結串列與樹](/articles/05/00_introduction)、[06 堆疊與佇列](/articles/06/00_introduction) | 指標操作、遞迴、單調堆疊 |
| 圖 | [07 網格圖](/articles/07/00_introduction)、[08 圖論](/articles/08/00_introduction) | BFS、DFS、最短路徑、拓撲排序、並查集 |
| 進階 | [09 位元運算](/articles/09/00_introduction)、[10 動態規劃](/articles/10/00_introduction)、[11 進階資料結構](/articles/11/00_introduction) | DP 的各種題型、樹狀陣列、線段樹 |
| 專題 | [12 數論](/articles/12/00_introduction)、[13 貪心](/articles/13/00_introduction)、[14 字串](/articles/14/00_introduction) | 質數、快速冪、區間貪心、KMP、回文 |

建議依表格由上往下學。每章的第 0 篇都是總覽和「問題 → 方法」的地圖，迷路時回去看。

想要更多練習，可以搭配[技巧課程](/patterns/topic/sliding-window)：每一課用互動的方式練一個模板。

## 4. 本章內容

| 文章 | 主題 |
|---|---|
| [01-1](/articles/01/01_complexity) | 複雜度分析：怎麼估算程式會跑多久 |
| [01-2](/articles/01/02_data_structures) | 基本資料結構：陣列、鏈結串列、樹的取捨 |
| [01-3](/articles/01/03_dynamic_array) | 動態陣列：為什麼 append 是 O(1) |
| [01-4](/articles/01/04_hashmap) | 雜湊表：O(1) 查詢的原理 |
| [01-5](/articles/01/05_linked_list_operations) | 鏈結串列的操作 |
| [01-6](/articles/01/06_stack_and_queue) | 堆疊與佇列的實作 |
| [01-7](/articles/01/07_heap) | 堆與優先佇列 |
| [01-8](/articles/01/08_tree) | 樹與二元搜尋樹 |
| [01-9](/articles/01/09_graph) | 圖的表示與遍歷 |
| [01-10](/articles/01/10_stl_containers) | C++ 容器與 Python 對照 |
| [01-11](/articles/01/11_advanced_structures) | 進階資料結構一覽 |

下一篇：[01-1 複雜度分析](/articles/01/01_complexity)。
