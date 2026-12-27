import heapq


def kth_largest(nums, k):
    """第 k 大的數：用大小為 k 的最小堆積，堆積頂端就是答案。"""
    heap = []                                     # 最小堆積，只留目前最大的 k 個數
    for x in nums:                                # @loop 依序看每個數
        heapq.heappush(heap, x)                   # @push 先放進堆積
        if len(heap) > k:                         # @check 超過 k 個，最小的一定不是前 k 大
            heapq.heappop(heap)                   # @pop 把最小的丟掉
    return heap[0]                                # @done 堆積頂端 = 前 k 大裡最小的 = 第 k 大
