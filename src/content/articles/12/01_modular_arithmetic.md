---
title: 12-1. 同餘與模運算
order: 1
description: 加、減、乘法的模運算規則、負數取餘數在 Python 與 C++ 的差異、除法的限制，以及組合數與大數取餘數
tags:
  - 數論
  - 同餘
  - 取餘數
date: '2026-12-06'
draft: false
---

# 同餘與模運算

`a ≡ b (mod m)` 讀作「`a` 和 `b` 對 `m` 同餘」，意思是 `a` 和 `b` 除以 `m` 的**餘數相同**，也就是 `m` 整除 `a − b`。

## 1. 運算規則

只要最後要的是「除以 `m` 的餘數」，加、減、乘都可以**隨時**先取餘數：

```
(a + b) mod m = ((a mod m) + (b mod m)) mod m
(a − b) mod m = ((a mod m) − (b mod m)) mod m      ← 結果可能是負的，要調整
(a × b) mod m = ((a mod m) × (b mod m)) mod m
```

**除法不行**：`(12 / 4) mod 5 = 3`，但 `(12 mod 5) / (4 mod 5) = 2 / 4` 不是整數。要做除法，必須改成「乘以**模反元素**」（見[快速冪](/articles/12/04_fast_power)）。

## 2. 負數取餘數

| 語言 | `−7 % 3` | 規則 |
|---|---|---|
| Python | `2` | 結果和除數同號（向下取整的除法） |
| C++ | `−1` | 結果和被除數同號（向零取整的除法） |

C++ 要得到非負的餘數：`((a % m) + m) % m`。減法取餘數時特別容易出錯：

```cpp
long long subMod(long long a, long long b, long long m) {
    return ((a - b) % m + m) % m;            // a − b 可能是負的
}
```

```python
def sub_mod(a, b, m):
    return (a - b) % m                       # Python 的 % 已經是非負的
```

## 3. 例題

### 例題 1：很長的數字取餘數

數字以字串給出，非常長（例如 10⁵ 位），求它除以 `m` 的餘數。從最高位開始：`r = (r × 10 + 這一位) mod m`。

```python
def big_mod(digits, m):
    r = 0
    for ch in digits:
        r = (r * 10 + int(ch)) % m
    return r
```

### 例題 2：[1015. Smallest Integer Divisible by K](https://leetcode.com/problems/smallest-integer-divisible-by-k/)

只由 1 組成的數（1、11、111、…），最短多長能被 `k` 整除？不存在回傳 `-1`。

不用真的算出那個數，只追蹤**餘數**：`r = (r × 10 + 1) mod k`。餘數只有 `k` 種，如果 `k` 步內沒有出現 0，就必定會開始循環，永遠不會出現 0。（`k` 是 2 或 5 的倍數時必定不行，因為結尾是 1。）

```python
def smallest_repunit_div_by_k(k):
    r = 0
    for length in range(1, k + 1):
        r = (r * 10 + 1) % k
        if r == 0:
            return length
    return -1
```

### 例題 3：[2575. Find the Divisibility Array of a String](https://leetcode.com/problems/find-the-divisibility-array-of-a-string/)

對每個前綴，判斷它能不能被 `m` 整除。就是例題 1 的過程，每一步都記錄。

```python
def divisibility_array(word, m):
    out, r = [], 0
    for ch in word:
        r = (r * 10 + int(ch)) % m
        out.append(1 if r == 0 else 0)
    return out
```

### 例題 4：[1010. Pairs of Songs With Total Durations Divisible by 60](https://leetcode.com/problems/pairs-of-songs-with-total-durations-divisible-by-60/)

有幾對歌曲的總長度是 60 的倍數？`(a + b) mod 60 = 0` ⇔ `a mod 60 + b mod 60 ≡ 0`。數每個餘數出現的次數，邊掃邊查「需要的餘數」`(60 − r) mod 60` 出現過幾次。

```python
def num_pairs_divisible_by_60(time):
    count = [0] * 60
    total = 0
    for t in time:
        r = t % 60
        total += count[(60 - r) % 60]        # r = 0 時需要的也是 0
        count[r] += 1
    return total
```

## 4. 組合數取餘數

`C(n, k) mod p`（`p` 是質數）最常用的做法是**預先算好階乘和階乘的模反元素**，之後每次 O(1)：

```
C(n, k) = n! × inv(k!) × inv((n − k)!)  (mod p)
```

模反元素的計算在[快速冪](/articles/12/04_fast_power)。如果 `n` 很小（例如 ≤ 1000），也可以直接用巴斯卡三角形 `C(n, k) = C(n − 1, k − 1) + C(n − 1, k)`，只需要加法：

```python
def pascal_mod(n, m):
    """C[i][j] = C(i, j) mod m，0 ≤ j ≤ i ≤ n。"""
    C = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        C[i][0] = 1
        for j in range(1, i + 1):
            C[i][j] = (C[i - 1][j - 1] + C[i - 1][j]) % m
    return C
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 加、減、乘的模運算 | O(1) | O(1) |
| 大數取餘數（d 位數） | O(d) | O(1) |

## 6. 常見錯誤

1. **C++ 減法取餘數變成負數**：要加 `m` 再取一次。
2. **乘法溢位**：C++ 兩個 `int` 的餘數相乘可能超過 32 位元，要先轉成 `long long`。
3. **對除法取餘數**：要改成乘以模反元素。
4. **只在最後才取餘數**：中間的數字早就溢位了（Python 不會溢位，但會變得非常慢）。
5. **把「答案取餘數後的最大值」當成「最大值取餘數」**：取餘數會打亂大小關係，比較大小要在取餘數之前。

## 練習

- [1015](https://leetcode.com/problems/smallest-integer-divisible-by-k/)、[2575](https://leetcode.com/problems/find-the-divisibility-array-of-a-string/)、[1010](https://leetcode.com/problems/pairs-of-songs-with-total-durations-divisible-by-60/)（本篇例題）
- [974. Subarray Sums Divisible by K](https://leetcode.com/problems/subarray-sums-divisible-by-k/)：前綴和的餘數，見 [11-1](/articles/11/01_prefix_sum)
- [1922. Count Good Numbers](https://leetcode.com/problems/count-good-numbers/)：需要快速冪

下一篇：[12-2 最大公因數與最小公倍數](/articles/12/02_gcd_lcm)。
