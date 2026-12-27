---
title: 13-2. 序列貪心
order: 2
description: 排序配對、最遠可達距離、加油站、分糖果、最小字典序與身高重建六類序列問題
tags:
  - 貪心
  - 排序
  - 單調堆疊
  - 跳躍遊戲
date: '2026-12-06'
draft: false
---

# 序列貪心

| 類型 | 核心想法 | 代表題 |
| --- | --- | --- |
| 排序 + 配對 | 小的配小的，不浪費 | 455、881 |
| 最遠可達 | 只記「目前最遠能到哪」 | 55、45 |
| 加油站 | 累計虧損時，起點必定在虧損點之後 | 134 |
| 兩側限制 | 左右各掃一次，取較大 | 135 |
| 字典序 | 前面的位越小越好，單調堆疊 | 402、316 |
| 插入順序 | 先放限制最強的 | 406 |

## 1. 排序與配對

### 例題 1：[455. Assign Cookies](https://leetcode.com/problems/assign-cookies/)

小孩的胃口 `g[i]`、餅乾大小 `s[j]`，`s[j] ≥ g[i]` 才能滿足。最多滿足幾個小孩？

兩者都排序。對每塊餅乾（由小到大），若能滿足尚未分配且**胃口最小**的小孩，則分配給他；否則這塊餅乾無法滿足任何人，直接捨棄。

**交換論證**：如果最佳解把較大的餅乾給了胃口小的小孩，換成恰好夠的小餅乾，大餅乾留給後面，結果不會變差。

```python
def find_content_children(g, s):
    g.sort()
    s.sort()
    i = 0
    for cookie in s:
        if i < len(g) and cookie >= g[i]:
            i += 1
    return i
```

### 例題 2：[881. Boats to Save People](https://leetcode.com/problems/boats-to-save-people/)

每艘船最多載 2 人、載重 `limit`。最少幾艘船？排序後雙指標：最重的人必須上船，能帶上最輕的就一起帶（最輕的人是最容易配對的；如果連最輕的都帶不了，最重的只能自己一艘）。

```python
def num_rescue_boats(people, limit):
    people.sort()
    i, j, boats = 0, len(people) - 1, 0
    while i <= j:
        if people[i] + people[j] <= limit:
            i += 1
        j -= 1
        boats += 1
    return boats
```

## 2. 最遠可達

### 例題 3：[55. Jump Game](https://leetcode.com/problems/jump-game/)

`nums[i]` 是從 `i` 最多能跳幾格。能不能到達最後一格？

不用記「從哪裡跳」，只要記**目前最遠能到哪**：能到 `i`，就能到 `i` 之前的每一格，也能到 `i + nums[i]` 以內的每一格。

```python
def can_jump(nums):
    far = 0
    for i, x in enumerate(nums):
        if i > far:                       # 到不了 i
            return False
        far = max(far, i + x)
    return True
```

### 例題 4：[45. Jump Game II](https://leetcode.com/problems/jump-game-ii/)

最少跳幾次到最後一格（保證能到）？把位置分層：跳 0 次能到 `[0, 0]`，跳 1 次能到的是下一段……每一層裡找「下一層的最遠位置」。這是 BFS，只是每一層是連續的一段，所以 O(n)。

<array-viz data-id="jump-game"></array-viz>

```python
def jump(nums):
    jumps, end, far = 0, 0, 0
    for i in range(len(nums) - 1):        # 不用處理最後一格
        far = max(far, i + nums[i])
        if i == end:                      # 這一層掃完了，必須再跳一次
            jumps += 1
            end = far
    return jumps
```

```cpp
int jump(vector<int> &nums) {
    int jumps = 0, end = 0, far = 0;
    for (int i = 0; i + 1 < (int)nums.size(); i++) {
        far = max(far, i + nums[i]);
        if (i == end) {
            jumps++;
            end = far;
        }
    }
    return jumps;
}
```

## 3. 加油站

### 例題 5：[134. Gas Station](https://leetcode.com/problems/gas-station/)

環狀路線，第 `i` 站加 `gas[i]`，開到下一站耗 `cost[i]`。從哪一站出發能繞一圈？保證答案唯一，沒有回傳 −1。

兩個事實：

1. **總油量 < 總耗油 ⇒ 不可能**；否則必定有解。
2. 從 `start` 出發，第一次在 `i` 之後油量變負，那 `start..i` 之間的任何一站都不能當起點：從 `start` 走到它們時油量 ≥ 0，從它們出發只會更少（少了前面累積的非負油量）。所以下一個候選起點是 `i + 1`。

```python
def can_complete_circuit(gas, cost):
    if sum(gas) < sum(cost):
        return -1
    start, tank = 0, 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:
            start, tank = i + 1, 0
    return start
```

另一個角度：`diff[i] = gas[i] − cost[i]` 的前綴和最低點之後，就是起點。

## 4. 兩側限制

### 例題 6：[135. Candy](https://leetcode.com/problems/candy/)

每人至少 1 顆；分數比相鄰的人高，就要拿得比他多。最少要幾顆糖？

限制來自左右兩邊。**分開處理**：左→右掃一次滿足「比左邊高就多拿」，右→左掃一次滿足「比右邊高就多拿」，每人取兩者較大值。

<array-viz data-id="candy"></array-viz>

為什麼是最少？`left[i]` 是「只看左邊的限制」時的最小值（從 `i` 往左的嚴格遞增長度），`right[i]` 同理，任何合法分配都至少要 `max(left[i], right[i])`，而這個值本身就合法。

```python
def candy(ratings):
    n = len(ratings)
    left = [1] * n
    for i in range(1, n):
        if ratings[i] > ratings[i - 1]:
            left[i] = left[i - 1] + 1
    total = left[-1]
    right = 1
    for i in range(n - 2, -1, -1):
        right = right + 1 if ratings[i] > ratings[i + 1] else 1
        total += max(left[i], right)
    return total
```

## 5. 字典序貪心

### 例題 7：[402. Remove K Digits](https://leetcode.com/problems/remove-k-digits/)

從數字字串刪掉 `k` 位，讓剩下的數最小。

**越前面的位影響越大**。掃描時，如果前一位比現在這一位大，刪掉前一位必定更好（那一位變小了，前面不變）。這就是[單調堆疊](/articles/06/02_next_greater_element)：維持遞增，遇到較小的數就把前面較大的彈出（最多彈 `k` 次）。

```python
def remove_kdigits(num, k):
    stack = []
    for d in num:
        while k and stack and stack[-1] > d:
            stack.pop()
            k -= 1
        stack.append(d)
    if k:
        stack = stack[:-k]                # 還沒刪完：已經遞增，刪最後面的
    return ''.join(stack).lstrip('0') or '0'
```

### 例題 8：[316. Remove Duplicate Letters](https://leetcode.com/problems/remove-duplicate-letters/)

每個字母只留一次，結果字典序最小。和 402 一樣用單調堆疊，但只有在「堆疊頂端的字母後面還會再出現」時才能彈出。

```python
def remove_duplicate_letters(s):
    last = {c: i for i, c in enumerate(s)}
    stack, in_stack = [], set()
    for i, c in enumerate(s):
        if c in in_stack:
            continue
        while stack and stack[-1] > c and last[stack[-1]] > i:
            in_stack.remove(stack.pop())
        stack.append(c)
        in_stack.add(c)
    return ''.join(stack)
```

## 6. 插入順序

### 例題 9：[406. Queue Reconstruction by Height](https://leetcode.com/problems/queue-reconstruction-by-height/)

每個人 `[h, k]`：身高 `h`，前面有 `k` 個身高 ≥ h 的人。重建隊伍。

**先放高的人**（身高相同時 `k` 小的先）。放矮的人時，已經在隊伍裡的都比他高或一樣高，所以直接插在位置 `k` 就對了；之後再插入的人都更矮，不會影響他的 `k`。

```python
def reconstruct_queue(people):
    people.sort(key=lambda p: (-p[0], p[1]))
    queue = []
    for p in people:
        queue.insert(p[1], p)
    return queue
```

O(n²)（插入），n ≤ 2000 沒問題。

## 7. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 排序與配對 | O(n log n) | O(1)（不含排序） |
| 最遠可達、加油站 | O(n) | O(1) |
| 兩側限制、字典序 | O(n) | O(n) |
| 插入順序（身高重建） | O(n²) | O(n) |

## 8. 常見錯誤

1. **沒找反例就寫**：例如分糖果只掃一次，`[1, 3, 2, 1]` 就會錯。
2. **跳躍遊戲 II 迴圈跑到最後一格**：在最後一格 `i == end` 時會多算一次。
3. **加油站沒有先判斷總和**。
4. **402 忘了處理前導零和「全部刪光」的情況**。
5. **406 排序方向**：身高遞減、`k` 遞增。

## 練習

- [455](https://leetcode.com/problems/assign-cookies/)、[881](https://leetcode.com/problems/boats-to-save-people/)、[55](https://leetcode.com/problems/jump-game/)、[45](https://leetcode.com/problems/jump-game-ii/)、[134](https://leetcode.com/problems/gas-station/)、[135](https://leetcode.com/problems/candy/)、[402](https://leetcode.com/problems/remove-k-digits/)、[316](https://leetcode.com/problems/remove-duplicate-letters/)、[406](https://leetcode.com/problems/queue-reconstruction-by-height/)（本篇例題）
- [763. Partition Labels](https://leetcode.com/problems/partition-labels/)：最遠可達的變形
- [1005. Maximize Sum Of Array After K Negations](https://leetcode.com/problems/maximize-sum-of-array-after-k-negations/)
- 技巧課程：[維護最遠距離](/patterns/greedy-reach)、[排序後配對](/patterns/sort-match)、[字典序](/patterns/lexicographic)

下一篇：[13-3 堆積與貪心](/articles/13/03_heap_greedy)。
