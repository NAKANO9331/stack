import heapq


def kth_largest_value(matrix, k):
    m, n = len(matrix), len(matrix[0])
    pre = [[0] * (n + 1) for _ in range(m + 1)]   # pre[i][j]：左上角到 (i-1, j-1) 的異或
    heap = []
    for i in range(m):
        for j in range(n):
            pre[i + 1][j + 1] = pre[i][j + 1] ^ pre[i + 1][j] ^ pre[i][j] ^ matrix[i][j]
            v = pre[i + 1][j + 1]
            if len(heap) < k:
                heapq.heappush(heap, v)
            else:
                heapq.heappushpop(heap, v)
    return heap[0]
