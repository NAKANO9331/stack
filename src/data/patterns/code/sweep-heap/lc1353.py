import heapq


def max_events(events):
    events = sorted(events)
    heap = []                                     # 最小堆積：目前能參加的會議的結束日
    i, day, ans, n = 0, 0, 0, len(events)
    while i < n or heap:
        if not heap:
            day = events[i][0]                    # 沒有可參加的，跳到下一場的開始日
        while i < n and events[i][0] <= day:      # 今天開始的會議，全部加進來
            heapq.heappush(heap, events[i][1])
            i += 1
        while heap and heap[0] < day:             # 已經過期的，丟掉
            heapq.heappop(heap)
        if heap:
            heapq.heappop(heap)                   # 參加「最快結束」的那一場
            ans += 1
        day += 1
    return ans
