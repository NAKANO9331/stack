import heapq


def connect_sticks(sticks):
    heap = list(sticks)                           # 最小堆積：每次合併最短的兩根
    heapq.heapify(heap)
    cost = 0
    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        cost += a + b                             # 合併的代價就是兩根的長度和
        heapq.heappush(heap, a + b)
    return cost
