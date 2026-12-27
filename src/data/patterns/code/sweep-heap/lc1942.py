import heapq


def smallest_chair(times, target_friend):
    n = len(times)
    free = list(range(n))                         # 最小堆積：目前空著的椅子編號
    heapq.heapify(free)
    busy = []                                     # 最小堆積：(離開時間, 椅子編號)
    for i in sorted(range(n), key=lambda i: times[i][0]):
        arrive, leave = times[i]
        while busy and busy[0][0] <= arrive:      # 已經離開的人，把椅子還回來
            heapq.heappush(free, heapq.heappop(busy)[1])
        chair = heapq.heappop(free)               # 拿編號最小的空椅子
        if i == target_friend:
            return chair
        heapq.heappush(busy, (leave, chair))
