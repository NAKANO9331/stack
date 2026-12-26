import heapq


def count_paths(n, roads):
    MOD = 10 ** 9 + 7
    graph = [[] for _ in range(n)]
    for u, v, t in roads:
        graph[u].append((v, t))
        graph[v].append((u, t))
    INF = float("inf")
    dist = [INF] * n
    ways = [0] * n                                # ways[x]：到 x 的最短路徑有幾條
    dist[0], ways[0] = 0, 1
    heap = [(0, 0)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, t in graph[u]:
            if d + t < dist[v]:                   # 找到更短的：條數重來
                dist[v] = d + t
                ways[v] = ways[u]
                heapq.heappush(heap, (dist[v], v))
            elif d + t == dist[v]:                # 一樣短：條數累加
                ways[v] = (ways[v] + ways[u]) % MOD
    return ways[n - 1]
