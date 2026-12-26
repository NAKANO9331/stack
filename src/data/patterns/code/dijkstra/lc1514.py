import heapq


def max_probability(n, edges, succ_prob, start, end):
    graph = [[] for _ in range(n)]
    for (u, v), p in zip(edges, succ_prob):
        graph[u].append((v, p))
        graph[v].append((u, p))
    best = [0.0] * n                              # best[x]：到 x 的最大成功機率
    best[start] = 1.0
    heap = [(-1.0, start)]                        # 要「最大」機率：存負數，讓機率大的先出來
    while heap:
        neg, u = heapq.heappop(heap)
        p = -neg
        if p < best[u]:
            continue
        for v, w in graph[u]:
            if p * w > best[v]:                   # 距離是「相加」，機率是「相乘」；越乘越小，仍符合 Dijkstra 的前提
                best[v] = p * w
                heapq.heappush(heap, (-best[v], v))
    return best[end]
