import heapq


def network_delay_time(times, n, k):
    graph = [[] for _ in range(n + 1)]            # 節點編號 1 到 n
    for u, v, w in times:
        graph[u].append((v, w))
    INF = float("inf")
    dist = [INF] * (n + 1)
    dist[k] = 0
    heap = [(0, k)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
    ans = max(dist[1:])                           # 訊號傳到「最遠」的點，才算全部收到
    return -1 if ans == INF else ans
