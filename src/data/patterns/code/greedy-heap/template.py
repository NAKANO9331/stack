import heapq


def last_stone_weight(stones):
    """每次取出最重的兩塊互相撞擊，剩下的放回去；回傳最後剩下的重量。"""
    heap = [-s for s in stones]                   # Python 只有最小堆積：全部取負數，就變成最大堆積
    heapq.heapify(heap)
    while len(heap) > 1:                          # @loop 還剩兩塊以上，就能再撞一次
        a = -heapq.heappop(heap)                  # @pop 取出最重的
        b = -heapq.heappop(heap)                  # @pop 再取出次重的
        if a != b:                                # @check 不一樣重，會剩下一塊
            heapq.heappush(heap, -(a - b))        # @push 剩下的放回堆積裡
    return -heap[0] if heap else 0                # @done 最後剩一塊，或一塊也不剩
