---
title: 09-2. 子集合列舉與逐位計算
order: 2
description: 列舉所有子集合與指定遮罩的所有子遮罩；將問題分解為獨立的位元，求解單一數字、區間 AND 與所有數對的 XOR
tags:
  - 位元運算
  - 子集合列舉
  - 逐位統計
date: '2026-12-06'
draft: false
---

# 子集合列舉與逐位計算

## 1. 列舉所有子集合

`n` 個元素的所有子集合，正好對應 `0 … 2ⁿ − 1` 這些整數。

```python
def all_subsets(nums):
    n = len(nums)
    return [[nums[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]
```

## 2. 列舉遮罩的所有子遮罩

給定 `mask`，列出所有 `sub ⊆ mask`。技巧：`sub = (sub − 1) & mask` 會依序產生**比目前小的下一個子遮罩**。

```python
def submasks(mask):
    """由大到小列出 mask 的所有子遮罩（包含 mask 本身和 0）。"""
    out = []
    sub = mask
    while True:
        out.append(sub)
        if sub == 0:
            break
        sub = (sub - 1) & mask
    return out
```

**正確性**：`sub − 1` 把 `sub` 最低位的 1 變成 0、它右邊全部變成 1；再 `& mask`，只保留 `mask` 允許的位置。這正好是「把子遮罩當成只看 mask 那幾位的二進位數，減 1」。

**複雜度**：對所有 `mask` 各列舉一次子遮罩，總共是 `3ⁿ`（每個元素有三種狀態：不在 mask、在 mask 不在 sub、都在）。`n = 15` 時約 1.4 × 10⁷，可以接受。

## 3. 逐位計算

許多題目雖然問的是整個數，但**每一個位元可以分開處理**，因為 AND、OR、XOR 都不會進位。

### 例題 1：[137. Single Number II](https://leetcode.com/problems/single-number-ii/)

每個數出現**三次**，只有一個出現一次。XOR 抵銷不了三次。改成：**每一位分別數 1 出現幾次**，除以 3 的餘數就是那個數在這一位的值。

```python
def single_number_ii(nums):
    result = 0
    for bit in range(32):
        count = sum(x >> bit & 1 for x in nums)
        if count % 3:
            result |= 1 << bit
    return result - (1 << 32) if result >> 31 else result     # 還原成 32 位元有號數
```

（Python 的負數右移會補 1，第 31 位以上都是 1；只看 0～31 位再自己轉回有號數就對了。）

### 例題 2：[260. Single Number III](https://leetcode.com/problems/single-number-iii/)

每個數出現兩次，只有**兩個**數各出現一次，找出它們。

全部 XOR 得到 `x = a ^ b`（不是 0，因為 `a ≠ b`）。`x` 的任一個 1（例如最低位的 1）表示 `a`、`b` 在那一位不同——用那一位把所有數分成兩組，`a`、`b` 分在不同組，每組各自 XOR 就得到它們。

```python
def single_number_iii(nums):
    x = 0
    for v in nums:
        x ^= v
    low = x & -x                             # a 和 b 在這一位不同
    a = 0
    for v in nums:
        if v & low:
            a ^= v
    return sorted([a, x ^ a])
```

### 例題 3：[201. Bitwise AND of Numbers Range](https://leetcode.com/problems/bitwise-and-of-numbers-range/)

`left` 到 `right` 所有整數的 AND。只要範圍裡有兩個相鄰的數，最低位就必定有 0 和 1，AND 起來是 0。結論：答案是 `left` 和 `right` 的**共同前綴**，後面補 0。

```python
def range_bitwise_and(left, right):
    shift = 0
    while left != right:
        left >>= 1
        right >>= 1
        shift += 1
    return left << shift
```

C++ 版本：

```cpp
int rangeBitwiseAnd(int left, int right) {
    int shift = 0;
    while (left != right) {
        left >>= 1;
        right >>= 1;
        shift++;
    }
    return left << shift;
}
```

### 例題 4：所有數對的 XOR 總和

求 `Σ (a[i] ^ a[j])`，`i < j`。暴力 O(n²)。逐位：在第 `b` 位，如果有 `c1` 個數是 1、`c0` 個數是 0，XOR 為 1 的數對有 `c0 × c1` 個，每個貢獻 `2^b`。O(n × 位數)。

```python
def sum_pair_xor(nums):
    total = 0
    for bit in range(max(nums, default=0).bit_length()):
        ones = sum(x >> bit & 1 for x in nums)
        total += ones * (len(nums) - ones) << bit
    return total
```

## 4. 前綴 XOR

和[前綴和](/articles/11/01_prefix_sum)一樣：`px[i]` = 前 `i` 個數的 XOR，區間 `[l, r]` 的 XOR = `px[r + 1] ^ px[l]`（XOR 的「減法」就是 XOR）。

### 例題 5：[1310. XOR Queries of a Subarray](https://leetcode.com/problems/xor-queries-of-a-subarray/)

```python
def xor_queries(arr, queries):
    px = [0]
    for v in arr:
        px.append(px[-1] ^ v)
    return [px[r + 1] ^ px[l] for l, r in queries]
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 列舉所有子集合 | O(n · 2ⁿ) | O(1)（不含輸出） |
| 列舉所有遮罩的子遮罩 | O(3ⁿ) | O(1) |
| 逐位統計（w 位元整數） | O(n · w) | O(1) |
| 前綴 XOR | 建立 O(n)，查詢 O(1) | O(n) |

## 6. 常見錯誤

1. **子遮罩列舉漏掉 0**：迴圈要在處理完 `sub == 0` 之後才結束。
2. **逐位統計時沒處理負數**：Python 只看 0～31 位，最後要轉回有號數。
3. **260 題用 `x & −x` 前沒確定 `x ≠ 0`**：題目保證兩數不同，所以沒問題；自己的變形要注意。
4. **3ⁿ 寫成 4ⁿ**：兩層迴圈分別列舉 mask 和 sub 再檢查 `sub ⊆ mask`，會變成 4ⁿ。

## 練習

- [137](https://leetcode.com/problems/single-number-ii/)、[260](https://leetcode.com/problems/single-number-iii/)、[201](https://leetcode.com/problems/bitwise-and-of-numbers-range/)、[1310](https://leetcode.com/problems/xor-queries-of-a-subarray/)（本篇例題）
- [78. Subsets](https://leetcode.com/problems/subsets/)：用位元列舉
- [1442. Count Triplets That Can Form Two Arrays of Equal XOR](https://leetcode.com/problems/count-triplets-that-can-form-two-arrays-of-equal-xor/)：前綴 XOR
- 技巧課程：[XOR 技巧](/patterns/bit-xor)

下一篇：[09-3 內建位元函式與 bitset](/articles/09/03_bit_library)。
