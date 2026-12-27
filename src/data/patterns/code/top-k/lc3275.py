import heapq


def results_array(queries, k):
    heap = []                                     # 最大堆積（存負數）：目前最近的 k 個距離
    ans = []
    for x, y in queries:
        heapq.heappush(heap, -(abs(x) + abs(y)))
        if len(heap) > k:
            heapq.heappop(heap)                   # 丟掉最遠的
        ans.append(-heap[0] if len(heap) == k else -1)   # 堆積頂端 = 第 k 近
    return ans
