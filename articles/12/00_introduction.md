---
title: 12-0. 數論總覽：解題會用到的整數性質
order: 0
description: 數論在演算法題目中主要出現在四個地方：取餘數避免溢位、最大公因數、質數、快速冪；整理它們的關係與本章的學習路線
tags:
  - 數論
  - 基礎概念
date: '2026-12-06'
draft: false
---

# 數論總覽：解題會用到的整數性質

數論研究整數的性質。在演算法題目裡，它通常不是主角，而是**工具**：

| 情境 | 需要的工具 | 文章 |
|---|---|---|
| 答案很大，題目說「對 10⁹ + 7 取餘數」 | 同餘的運算規則 | [12-1](/articles/12/01_modular_arithmetic) |
| 分數化簡、週期、對齊 | 最大公因數、最小公倍數 | [12-2](/articles/12/02_gcd_lcm) |
| 因數分解、判斷質數、大量質數 | 試除法、篩法 | [12-3](/articles/12/03_prime) |
| 計算 `aⁿ mod m`、`n` 很大 | 快速冪 | [12-4](/articles/12/04_fast_power) |
| 除法取餘數（模反元素）、組合數 | 費馬小定理、擴展歐幾里得 | [12-4](/articles/12/04_fast_power)、[12-6](/articles/12/06_extended_euclidean) |
| 和 `n` 互質的數有幾個 | 歐拉函數 | [12-5](/articles/12/05_euler_phi) |
| 大範圍的質數、互質的計數 | 區段篩、莫比烏斯函數 | [12-7](/articles/12/07_advanced_topics) |

## 1. 一個例子：為什麼要取餘數

計算 `n!`：`20!` 已經超過 64 位元整數的上限。題目通常要求「對 `10⁹ + 7` 取餘數」，而且**可以在每一步就取**，數字永遠不會變大：

```python
MOD = 10**9 + 7


def factorial_mod(n):
    result = 1
    for i in range(2, n + 1):
        result = result * i % MOD            # 每一步都取餘數
    return result
```

為什麼可以每一步都取？因為 `(a × b) mod m = ((a mod m) × (b mod m)) mod m`——下一篇會說明加、減、乘都可以這樣做，但**除法不行**。

## 2. 為什麼是 10⁹ + 7

- 它是**質數**：這樣除法可以用「乘以模反元素」代替（[費馬小定理](/articles/12/04_fast_power)）。
- 它小於 2³⁰：兩個餘數相加不會超過 32 位元有號整數；兩個餘數相乘小於 2⁶⁰，不會超過 64 位元。
- 它夠大：不同的答案取餘數後撞在一起的機率很低。

另一個常見的模數是 `998244353`（也是質數，而且很適合快速數論轉換）。

## 3. 本章的學習順序

1. [同餘](/articles/12/01_modular_arithmetic)：取餘數的規則，負數怎麼處理。
2. [GCD 與 LCM](/articles/12/02_gcd_lcm)：輾轉相除法。
3. [質數](/articles/12/03_prime)：判斷、分解、篩法。
4. [快速冪](/articles/12/04_fast_power)：`O(log n)` 算冪次與模反元素。
5. 會員進階：[歐拉函數](/articles/12/05_euler_phi)、[擴展歐幾里得](/articles/12/06_extended_euclidean)、[莫比烏斯與區段篩](/articles/12/07_advanced_topics)。

技巧課程：[GCD](/patterns/math-gcd)、[質數篩](/patterns/math-sieve)。

## 小結

- 數論在解題中多半是工具：取餘數、GCD、質數、快速冪。
- 「對 10⁹ + 7 取餘數」時，加減乘可以隨時取，除法要用模反元素。

下一篇：[12-1 同餘](/articles/12/01_modular_arithmetic)。
