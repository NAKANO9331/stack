---
title: 13-3. 堆 + 貪心：反覆取最小、延後決定
order: 3
description: 當「最好的選擇」會隨著過程改變，就用堆隨時取出目前最好的：Huffman 式合併、任務冷卻、IPO 的「解鎖後再挑」、課程排程的「先選了再反悔」，以及天際線的掃描線
tags:
  - 貪心
  - 堆
  - 優先佇列
  - 掃描線
date: '2026-12-06'
draft: false
---

# 堆 + 貪心：反覆取最小、延後決定

上一篇的貪心只要排序一次。但有些題目**每做一個選擇，候選就會改變**（合併後產生新的數、時間推進後解鎖新的選項）。這時用[堆](/articles/11/03_heap_intro)隨時取出「目前最好的」，每次 O(log n)。

三種常見模式：

| 模式 | 做法 | 代表題 |
| --- | --- | --- |
| 反覆合併最小的 | 取兩個最小、合併、放回 | 1167、Huffman |
| 解鎖後再挑 | 按條件排序，可選的放進堆，每次取最好的 | 502、1353 |
| 先選再反悔 | 先全部接受，違反限制時丟掉最差的 | 630、871 |

## 1. 反覆合併最小的：Huffman

### 例題 1：[1167. Minimum Cost to Connect Sticks](https://leetcode.com/problems/minimum-cost-to-connect-sticks/)

每次把兩根長 `x`、`y` 的棍子接起來，成本 `x + y`。全部接成一根的最小成本？

把合併過程畫成一棵樹：每根原始棍子的長度，會被算進成本「它的深度」次。所以**越長的棍子越應該靠近根**，也就是越晚合併。每次合併**目前最短的兩根**——這就是 Huffman 編碼的建樹方式。

**交換論證**：最佳的合併樹中，最深的兩個葉子是兄弟。如果它們不是最短的兩根，把最短的換到最深的位置，成本不會增加。

```python
import heapq


def connect_sticks(sticks):
    heapq.heapify(sticks)
    cost = 0
    while len(sticks) > 1:
        x = heapq.heappop(sticks)
        y = heapq.heappop(sticks)
        cost += x + y
        heapq.heappush(sticks, x + y)
    return cost
```

```cpp
long long connectSticks(vector<int> &sticks) {
    priority_queue<long long, vector<long long>, greater<long long>> pq(sticks.begin(), sticks.end());
    long long cost = 0;
    while (pq.size() > 1) {
        long long x = pq.top(); pq.pop();
        long long y = pq.top(); pq.pop();
        cost += x + y;
        pq.push(x + y);
    }
    return cost;
}
```

注意 C++ 的 `priority_queue` 預設是**最大堆**，要用 `greater<>` 才是最小堆。

## 2. 任務排程

### 例題 2：[621. Task Scheduler](https://leetcode.com/problems/task-scheduler/)

同一種任務之間至少要隔 `n` 個時間單位（可以閒置），最少要多少時間？

**模擬（堆）**：每一輪 `n + 1` 個時間單位，從剩餘次數最多的任務開始各做一次——剩最多的最容易卡住，要優先消化。

```python
from collections import Counter


def least_interval(tasks, n):
    heap = [-c for c in Counter(tasks).values()]
    heapq.heapify(heap)
    time = 0
    while heap:
        done, used = [], 0
        for _ in range(n + 1):           # 一輪 n + 1 格
            if heap:
                c = -heapq.heappop(heap) - 1
                used += 1
                if c:
                    done.append(c)
        for c in done:
            heapq.heappush(heap, -c)
        time += n + 1 if heap else used  # 最後一輪不用補閒置
    return time
```

也可以直接用**公式**：設最多的任務出現 `m` 次、有 `k` 種任務出現 `m` 次。把它們排成 `m` 個框，前 `m − 1` 框每框長 `n + 1`，最後一框只放那 `k` 種：

```
答案 = max(len(tasks), (m − 1) × (n + 1) + k)
```

其他任務塞進框的空位；空位不夠時，代表根本不需要閒置，答案就是任務總數。

```python
def least_interval_formula(tasks, n):
    cnt = Counter(tasks).values()
    m = max(cnt)
    k = sum(1 for c in cnt if c == m)
    return max(len(tasks), (m - 1) * (n + 1) + k)
```

## 3. 解鎖後再挑

### 例題 3：[502. IPO](https://leetcode.com/problems/ipo/)

初始資本 `w`，最多做 `k` 個專案。專案 `i` 需要資本 `capital[i]`、完成後淨賺 `profits[i]`。最後資本最多是多少？

每一步，在**目前做得起**的專案中，選利潤最高的（資本只會增加，做得起的集合只會變大，先拿利潤最大的不會讓之後的選擇變少）。

按需要的資本排序，資本增加時把新解鎖的專案推進最大堆：

```python
def find_maximized_capital(k, w, profits, capital):
    projects = sorted(zip(capital, profits))
    heap, i = [], 0
    for _ in range(k):
        while i < len(projects) and projects[i][0] <= w:
            heapq.heappush(heap, -projects[i][1])
            i += 1
        if not heap:
            break
        w -= heapq.heappop(heap)
    return w
```

### 例題 4：[1353. Maximum Number of Events That Can Be Attended](https://leetcode.com/problems/maximum-number-of-events-that-can-be-attended/)

每個活動 `[start, end]`，一天只能參加一個活動（參加一天就算）。最多參加幾個？

逐日推進：把今天開始的活動放進堆（以結束日排序），丟掉已過期的，參加**最快結束**的那一個（它最急，其他的之後還有機會）。

```python
def max_events(events):
    events.sort()
    heap, i, day, count = [], 0, 0, 0
    n = len(events)
    while i < n or heap:
        if not heap:
            day = max(day, events[i][0])   # 跳到下一個活動開始的日子
        while i < n and events[i][0] <= day:
            heapq.heappush(heap, events[i][1])
            i += 1
        while heap and heap[0] < day:      # 已經結束的
            heapq.heappop(heap)
        if heap:
            heapq.heappop(heap)
            count += 1
            day += 1
    return count
```

## 4. 先選再反悔

### 例題 5：[630. Course Schedule III](https://leetcode.com/problems/course-schedule-iii/)

課程 `[duration, lastDay]`，要在 `lastDay` 之前（含）上完。一次只能上一門。最多上幾門？

1. 按 `lastDay` 排序（截止早的先上，交換論證同區間排程）。
2. 依序**先選**每門課；如果總時間超過這門課的截止日，就**反悔**：丟掉已選課程中 `duration` 最長的那門。

丟最長的那門：門數只少 1，但騰出最多時間，對後面最有利。用最大堆維護已選課程的時長。

```python
def schedule_course(courses):
    courses.sort(key=lambda c: c[1])
    heap, total = [], 0
    for d, last in courses:
        heapq.heappush(heap, -d)
        total += d
        if total > last:
            total += heapq.heappop(heap)   # 加上負數 = 減掉最長的
    return len(heap)
```

### 例題 6：[871. Minimum Number of Refueling Stops](https://leetcode.com/problems/minimum-number-of-refueling-stops/)

開車到 `target`，路上有加油站 `[position, fuel]`。最少加幾次油？

一路開過去，把經過的加油站油量放進最大堆（「當時可以加，先記著」）。油不夠到下一個點時，才**回頭假裝**在經過的加油站中油最多的那站加過油。

```python
def min_refuel_stops(target, start_fuel, stations):
    heap, fuel, stops = [], start_fuel, 0
    for pos, gas in stations + [[target, 0]]:
        while fuel < pos and heap:
            fuel -= heapq.heappop(heap)
            stops += 1
        if fuel < pos:
            return -1
        heapq.heappush(heap, -gas)
    return stops
```

## 5. 掃描線 + 堆：天際線

### 例題 7：[218. The Skyline Problem](https://leetcode.com/problems/the-skyline-problem/)

大樓 `[left, right, height]`，輸出輪廓線的轉折點。

把所有 `left`、`right` 當作事件，由左往右掃。在每個 x，堆裡放「目前覆蓋這個 x 的大樓高度」（最大堆，過期的延後刪除）。最高高度改變時，就是一個轉折點。

```python
def get_skyline(buildings):
    xs = sorted({x for b in buildings for x in (b[0], b[1])})
    buildings = sorted(buildings)
    heap, i, out = [], 0, []               # heap 存 (-height, right)
    for x in xs:
        while i < len(buildings) and buildings[i][0] <= x:
            l, r, h = buildings[i]
            heapq.heappush(heap, (-h, r))
            i += 1
        while heap and heap[0][1] <= x:   # 右端 ≤ x 的已經結束
            heapq.heappop(heap)
        h = -heap[0][0] if heap else 0
        if not out or out[-1][1] != h:
            out.append([x, h])
    return out
```

只需要檢查 `heap[0]` 是否過期（延後刪除）：底下過期的元素總有一天會浮到頂端再被刪掉。

## 6. 常見錯誤

1. **Python 的 `heapq` 只有最小堆**：最大堆要存負數，取出時記得變號。
2. **C++ `priority_queue` 是最大堆**：最小堆要 `greater<>`。
3. **「反悔」型題目沒有先排序**：630 必須按截止日排序。
4. **延後刪除忘了在讀頂端之前清掉過期的**。
5. **621 的公式忘了和任務總數取 max**。

## 練習

- [1167](https://leetcode.com/problems/minimum-cost-to-connect-sticks/)、[621](https://leetcode.com/problems/task-scheduler/)、[502](https://leetcode.com/problems/ipo/)、[1353](https://leetcode.com/problems/maximum-number-of-events-that-can-be-attended/)、[630](https://leetcode.com/problems/course-schedule-iii/)、[871](https://leetcode.com/problems/minimum-number-of-refueling-stops/)、[218](https://leetcode.com/problems/the-skyline-problem/)（本篇例題）
- [1642. Furthest Building You Can Reach](https://leetcode.com/problems/furthest-building-you-can-reach/)：梯子留給最大的落差（反悔型）
- [767. Reorganize String](https://leetcode.com/problems/reorganize-string/)：每次放剩最多的字母
- 技巧課程：[堆・反覆取極值的貪心](/patterns/greedy-heap)、[堆・掃描時間線](/patterns/sweep-heap)

下一篇：[13-4 A* 演算法](/articles/13/04_astar)。
