import heapq


def min_operations(nums, k):
    heap = list(nums)
    heapq.heapify(heap)
    ops = 0
    while len(heap) >= 2 and heap[0] < k:         # 最小的還不到 k，就一定要操作
        x = heapq.heappop(heap)
        y = heapq.heappop(heap)
        heapq.heappush(heap, min(x, y) * 2 + max(x, y))
        ops += 1
    return ops
