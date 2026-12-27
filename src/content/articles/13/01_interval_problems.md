---
title: 13-1. 區間問題
order: 1
description: 區間排程、區間覆蓋、區間分組與合併重疊區間四類問題的排序依據與證明
tags:
  - 貪心
  - 區間
  - 排序
  - 掃描線
date: '2026-12-06'
draft: false
---

# 區間問題

區間問題通常先**排序**，再進行一次掃描，關鍵在於**排序依據**：

| 問題 | 排序依據 | 掃描時維護 |
| --- | --- | --- |
| 選最多個不重疊 | 結束時間 | 上一個選中的結束時間 |
| 用最少區間蓋住 `[0, T]` | 開始時間 | 目前蓋到哪、下一步最遠能蓋到哪 |
| 最少要分幾組（會議室） | 開始時間 | 進行中的區間（堆積）或事件計數 |
| 合併重疊 | 開始時間 | 目前合併中的區間 |

端點定義：本篇的區間預設為 `[start, end)`，**`end == 下一個的 start` 不算重疊**。每題要看題目定義，這是最常見的錯誤來源。

## 1. 區間排程：最多不重疊區間

<array-viz data-id="interval-schedule"></array-viz>

[13-0](/articles/13/00_introduction) 已經用交換論證證明：**每次選結束最早、且和已選的不衝突的區間**。

```python
def max_non_overlapping(intervals):
    count, last_end = 0, float('-inf')
    for s, e in sorted(intervals, key=lambda x: x[1]):
        if s >= last_end:
            count += 1
            last_end = e
    return count
```

```cpp
int maxNonOverlapping(vector<pair<int, int>> iv) {
    sort(iv.begin(), iv.end(), [](auto &a, auto &b) { return a.second < b.second; });
    int count = 0;
    long long lastEnd = LLONG_MIN;
    for (auto [s, e] : iv)
        if (s >= lastEnd) {
            count++;
            lastEnd = e;
        }
    return count;
}
```

### 例題 1：[435. Non-overlapping Intervals](https://leetcode.com/problems/non-overlapping-intervals/)

最少移除幾個區間，讓剩下的互不重疊（端點相接不算重疊）？**移除最少 = 保留最多**，答案是 `n − max_non_overlapping`。

```python
def erase_overlap_intervals(intervals):
    return len(intervals) - max_non_overlapping(intervals)
```

### 例題 2：[452. Minimum Number of Arrows to Burst Balloons](https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/)

氣球是閉區間 `[x1, x2]`，一支箭射在 `x` 可以射破所有包含 `x` 的氣球。最少幾支箭？

按結束排序，箭射在**目前氣球的最右端**（盡量往右，才能同時射到更多後面的氣球）。下一個氣球的開始 `> arrow` 才需要新的箭——因為是閉區間，`==` 時已經射到了。

```python
def find_min_arrow_shots(points):
    arrows, arrow = 0, float('-inf')
    for s, e in sorted(points, key=lambda x: x[1]):
        if s > arrow:
            arrows += 1
            arrow = e
    return arrows
```

和 435 是同一個貪心，只有端點條件不同（`>=` vs `>`）。

## 2. 區間覆蓋：最少區間數

要用最少的區間蓋住 `[0, T]`。按開始排序，維護「目前已經蓋到 `covered`」。在所有**開始 ≤ covered** 的區間中，選結束最遠的那一個——這和[跳躍遊戲 II](/articles/13/02_sequence_greedy) 是同一個想法。

**正確性**：下一個區間必須從 `≤ covered` 的地方開始（否則中間有空隙）。在這些候選裡，延伸得最遠的能讓之後的選擇最多，換成任何其他候選都不會更好。

### 例題 3：[1024. Video Stitching](https://leetcode.com/problems/video-stitching/)

用最少的片段 `[s, e]` 剪出 `[0, time]`，做不到回傳 −1。

```python
def video_stitching(clips, time):
    clips.sort()
    count, covered, i = 0, 0, 0
    while covered < time:
        farthest = covered
        while i < len(clips) and clips[i][0] <= covered:
            farthest = max(farthest, clips[i][1])
            i += 1
        if farthest == covered:          # 沒有區間能往前延伸，有空隙
            return -1
        count += 1
        covered = farthest
    return count
```

### 例題 4：[1326. Minimum Number of Taps to Open to Water a Garden](https://leetcode.com/problems/minimum-number-of-taps-to-open-to-water-a-garden/)

位置 `i` 的水龍頭蓋住 `[i − ranges[i], i + ranges[i]]`，最少開幾個能蓋住 `[0, n]`？先轉成「從每個左端點最遠能到哪」，就變成跳躍遊戲。

```python
def min_taps(n, ranges):
    reach = [0] * (n + 1)                 # reach[l] = 從 l 開始的區間最遠到哪
    for i, r in enumerate(ranges):
        lo, hi = max(0, i - r), min(n, i + r)
        reach[lo] = max(reach[lo], hi)
    count, covered, farthest = 0, 0, 0
    for x in range(n):
        farthest = max(farthest, reach[x])
        if x == covered:                  # 走到目前覆蓋的邊界，必須再開一個
            if farthest <= x:
                return -1
            count += 1
            covered = farthest
    return count
```

## 3. 區間分組：最少會議室數

把區間分成若干組，同一組內互不重疊，最少幾組？答案 = **任一時刻同時進行的最大數量**（至少需要這麼多，而下面的貪心正好用這麼多）。

### 例題 5：[253. Meeting Rooms II](https://leetcode.com/problems/meeting-rooms-ii/)

**做法一：堆積**。按開始時間處理，堆積裡放每間會議室「最早結束的時間」。新會議開始時，如果最早結束的會議室已經空出來，就沿用它。

```python
import heapq


def min_meeting_rooms(intervals):
    ends = []
    for s, e in sorted(intervals):
        if ends and ends[0] <= s:        # 最早空出來的那間可以用
            heapq.heapreplace(ends, e)
        else:
            heapq.heappush(ends, e)
    return len(ends)
```

**做法二：掃描線**。開始 +1、結束 −1，排序後累加，最大值就是答案。同一時間點**先處理結束**（`[0,5)` 和 `[5,10)` 可以共用一間）。

```python
def min_meeting_rooms_sweep(intervals):
    events = []
    for s, e in intervals:
        events.append((s, 1))
        events.append((e, -1))
    events.sort()                         # 同時間 −1 排在 +1 前面
    cur = best = 0
    for _, d in events:
        cur += d
        best = max(best, cur)
    return best
```

```cpp
int minMeetingRooms(vector<vector<int>> &intervals) {
    vector<pair<int, int>> ev;
    for (auto &v : intervals) {
        ev.push_back({v[0], 1});
        ev.push_back({v[1], -1});
    }
    sort(ev.begin(), ev.end());
    int cur = 0, best = 0;
    for (auto [t, d] : ev) best = max(best, cur += d);
    return best;
}
```

## 4. 合併區間

### 例題 6：[56. Merge Intervals](https://leetcode.com/problems/merge-intervals/)

按開始排序後，每個區間要嘛和「目前合併中的區間」重疊（延伸它的結束），要嘛開始一個新的。題目中 `[1,4]` 和 `[4,5]` 要合併（閉區間）。

```python
def merge(intervals):
    out = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)   # 注意取 max：可能被前一個完全包住
        else:
            out.append([s, e])
    return out
```

```cpp
vector<vector<int>> mergeIntervals(vector<vector<int>> iv) {
    sort(iv.begin(), iv.end());
    vector<vector<int>> out;
    for (auto &v : iv) {
        if (!out.empty() && v[0] <= out.back()[1])
            out.back()[1] = max(out.back()[1], v[1]);
        else
            out.push_back(v);
    }
    return out;
}
```

### 例題 7：[57. Insert Interval](https://leetcode.com/problems/insert-interval/)

已排序、互不重疊的區間中插入一個新區間。分三段：完全在左邊的、和新區間重疊的（合併）、完全在右邊的。O(n)，不用重新排序。

```python
def insert(intervals, new):
    s, e = new
    left = [iv for iv in intervals if iv[1] < s]
    right = [iv for iv in intervals if iv[0] > e]
    mid = [iv for iv in intervals if not (iv[1] < s or iv[0] > e)]
    if mid:
        s = min(s, mid[0][0])
        e = max(e, mid[-1][1])
    return left + [[s, e]] + right
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 四類區間問題 | O(n log n) | O(n) |

時間由排序主導；掃描本身為 O(n)，使用堆積時為 O(n log n)。

## 6. 常見錯誤

1. **排序依據錯了**：排程按結束、覆蓋 / 分組 / 合併按開始。
2. **端點相接算不算重疊**：435（不算）、452（算）、56（算），要逐題確認 `<`、`<=`。
3. **合併時忘了 `max`**：`[1,10]` 之後的 `[2,3]` 會把結束縮回 3。
4. **掃描線同一時間點的順序**：半開區間要先結束再開始。
5. **覆蓋問題沒檢查空隙**：`farthest == covered` 時要回傳 −1。

## 練習

- [435](https://leetcode.com/problems/non-overlapping-intervals/)、[452](https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/)、[1024](https://leetcode.com/problems/video-stitching/)、[1326](https://leetcode.com/problems/minimum-number-of-taps-to-open-to-water-a-garden/)、[253](https://leetcode.com/problems/meeting-rooms-ii/)、[56](https://leetcode.com/problems/merge-intervals/)、[57](https://leetcode.com/problems/insert-interval/)（本篇例題）
- [646. Maximum Length of Pair Chain](https://leetcode.com/problems/maximum-length-of-pair-chain/)：區間排程的換皮
- [1288. Remove Covered Intervals](https://leetcode.com/problems/remove-covered-intervals/)：開始遞增、結束遞減排序
- 技巧課程：[區間排程](/patterns/greedy-interval)、[掃描時間線](/patterns/sweep-heap)

下一篇：[13-2 序列貪心](/articles/13/02_sequence_greedy)。
