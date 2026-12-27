---
title: 03-3. 相向雙指標
order: 3
description: 兩個指標由兩端向中間移動，每一步依據可證明的理由排除一端；應用於兩數和、三數之和、盛水容器、接雨水與回文
tags:
  - 雙指標
  - 相向雙指標
  - 排序
date: '2026-12-06'
draft: false
---

# 相向雙指標

`left` 從最左邊、`right` 從最右邊出發，向中間移動直到相遇。每一步移動其中一個指標，且移動必須滿足以下條件：

> **被排除的一端不可能屬於任何更佳的答案。**

此條件即為演算法的正確性依據；無法證明時，不能使用相向雙指標。

## 1. 例題：排序陣列的兩數和

### 例題 1：[167. Two Sum II - Input Array Is Sorted](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/)

已排序的陣列，找兩個數加起來等於 `target`，回傳它們的位置（從 1 開始）。題目保證恰好有一組解。

<array-viz data-id="two-sum-sorted"></array-viz>

- `nums[left] + nums[right] < target`：`nums[left]` 配上**最大**的 `nums[right]` 都不夠，配其他數更不夠，所以 `nums[left]` 不可能是答案，`left += 1`。
- `> target`：`nums[right]` 配上**最小**的 `nums[left]` 都太大，`right −= 1`。

```python
def two_sum_sorted(numbers, target):
    left, right = 0, len(numbers) - 1
    while left < right:
        s = numbers[left] + numbers[right]
        if s == target:
            return [left + 1, right + 1]
        if s < target:
            left += 1
        else:
            right -= 1
    return []
```

C++ 版本：

```cpp
vector<int> twoSumSorted(const vector<int>& numbers, int target) {
    int left = 0, right = (int)numbers.size() - 1;
    while (left < right) {
        int s = numbers[left] + numbers[right];
        if (s == target) return {left + 1, right + 1};
        if (s < target) left++;
        else right--;
    }
    return {};
}
```

### 例題 2：[15. 3Sum](https://leetcode.com/problems/3sum/)

找出所有和為 0 的三元組，**不能重複**。排序後，固定第一個數 `nums[i]`，剩下的就是「在 `i` 右邊找兩數和 = `−nums[i]`」。去重的關鍵：相同的數只當一次「第一個數」，找到一組後也要跳過相同的 `left`、`right`。

```python
def three_sum(nums):
    nums = sorted(nums)
    n = len(nums)
    out = []
    for i in range(n - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            continue                             # 同樣的第一個數只做一次
        if nums[i] > 0:
            break                                # 三個數都 > 0，不可能是 0
        left, right = i + 1, n - 1
        while left < right:
            s = nums[i] + nums[left] + nums[right]
            if s < 0:
                left += 1
            elif s > 0:
                right -= 1
            else:
                out.append([nums[i], nums[left], nums[right]])
                left += 1
                right -= 1
                while left < right and nums[left] == nums[left - 1]:
                    left += 1                    # 跳過重複
                while left < right and nums[right] == nums[right + 1]:
                    right -= 1
    return out
```

時間 `O(n²)`，比暴力 `O(n³)` 好。

## 2. 例題：依條件移動其中一端

### 例題 3：[11. Container With Most Water](https://leetcode.com/problems/container-with-most-water/)

`height[i]` 是第 `i` 條直線的高度，選兩條線和 x 軸組成容器，求最多能裝多少水（`min(高度) × 寬度`）。

從最寬的 `left = 0, right = n − 1` 開始。假設 `height[left] < height[right]`：以 `left` 為一邊的所有容器裡，寬度只會更窄、高度最多是 `height[left]`，**不可能比現在更大**，所以 `left` 可以排除，`left += 1`。反之移 `right`。

```python
def max_area(height):
    left, right = 0, len(height) - 1
    best = 0
    while left < right:
        best = max(best, min(height[left], height[right]) * (right - left))
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1
    return best
```

### 例題 4：[42. Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/)

`height` 是柱子高度，下雨後能接多少水？位置 `i` 的水量 = `min(左邊最高, 右邊最高) − height[i]`。

雙指標版本：維護 `left_max`（`left` 左邊含自己的最高）和 `right_max`。如果 `left_max < right_max`，位置 `left` 的右邊最高**至少**是 `right_max > left_max`，所以它的水量由 `left_max` 決定，可以直接算出來，`left` 右移。反之處理 `right`。

```python
def trap(height):
    left, right = 0, len(height) - 1
    left_max = right_max = 0
    water = 0
    while left <= right:
        left_max = max(left_max, height[left])
        right_max = max(right_max, height[right])
        if left_max < right_max:
            water += left_max - height[left]
            left += 1
        else:
            water += right_max - height[right]
            right -= 1
    return water
```

### 例題 5：[977. Squares of a Sorted Array](https://leetcode.com/problems/squares-of-a-sorted-array/)

已排序（可能有負數）的陣列，回傳每個數平方後排序的結果。平方最大的必定在**兩端**之一，所以從兩端比較，由大到小填入結果的尾端。

```python
def sorted_squares(nums):
    n = len(nums)
    out = [0] * n
    left, right = 0, n - 1
    for pos in range(n - 1, -1, -1):
        if abs(nums[left]) > abs(nums[right]):
            out[pos] = nums[left] ** 2
            left += 1
        else:
            out[pos] = nums[right] ** 2
            right -= 1
    return out
```

## 3. 例題：回文

### 例題 6：[125. Valid Palindrome](https://leetcode.com/problems/valid-palindrome/)

只看英文字母和數字、忽略大小寫，判斷是不是回文。兩端各自跳過不算的字元，再比較。

```python
def is_palindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        if not s[left].isalnum():
            left += 1
        elif not s[right].isalnum():
            right -= 1
        else:
            if s[left].lower() != s[right].lower():
                return False
            left += 1
            right -= 1
    return True
```

### 例題 7：[680. Valid Palindrome II](https://leetcode.com/problems/valid-palindrome-ii/)

最多刪除一個字元，能不能變成回文？兩端比較到第一個不相同的位置時，只有兩種選擇：刪左邊或刪右邊，各檢查一次剩下的部分。

```python
def valid_palindrome(s):
    def check(i, j):
        while i < j:
            if s[i] != s[j]:
                return False
            i += 1
            j -= 1
        return True

    left, right = 0, len(s) - 1
    while left < right:
        if s[left] != s[right]:
            return check(left + 1, right) or check(left, right - 1)
        left += 1
        right -= 1
    return True
```

## 4. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 已排序陣列的兩數和 | O(n) | O(1) |
| 三數之和 | O(n²) | O(1)（不含排序與輸出） |
| 盛水容器、接雨水 | O(n) | O(1) |
| 回文判定 | O(n) | O(1) |

## 5. 常見錯誤

1. **在沒排序的陣列上用相向雙指標找兩數和**：排除的理由依賴排序。（沒排序要用雜湊表。）
2. **3Sum 去重不完整**：第一個數、`left`、`right` 三處都要跳過重複。
3. **說不出移動的理由**：例如 11 題移「比較高」的那一端是錯的。
4. **`while left < right` 和 `<=` 混用**：接雨水需要處理到 `left == right` 那一格；兩數和不能用同一個數兩次，要 `<`。
5. **改變了需要回傳原始位置的陣列**：排序會打亂索引，需要原始位置時要先記下來。

## 練習

- [167](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/)、[15](https://leetcode.com/problems/3sum/)、[11](https://leetcode.com/problems/container-with-most-water/)、[42](https://leetcode.com/problems/trapping-rain-water/)、[977](https://leetcode.com/problems/squares-of-a-sorted-array/)、[125](https://leetcode.com/problems/valid-palindrome/)、[680](https://leetcode.com/problems/valid-palindrome-ii/)（本篇例題）
- [16. 3Sum Closest](https://leetcode.com/problems/3sum-closest/)、[18. 4Sum](https://leetcode.com/problems/4sum/)：同一個框架再多一層
- [881. Boats to Save People](https://leetcode.com/problems/boats-to-save-people/)：最重配最輕的貪心
- 技巧課程：[相向找和](/patterns/opposite-sum)、[兩端收縮](/patterns/opposite-shrink)

下一篇：[03-4 同向雙指標與快慢指標](/articles/03/04_same_direction_two_pointers)。
