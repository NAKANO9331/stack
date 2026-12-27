import heapq


def dijkstra(n, edges, src):
    """單源最短路徑（邊權不能是負的）。edges 的每一項是 (u, v, w)，回傳 src 到每個點的最短距離。"""
    graph = [[] for _ in range(n)]
    for u, v, w in edges:
        graph[u].append((v, w))
    INF = float("inf")
    dist = [INF] * n                              # dist[x]：目前已知，src 到 x 的最短距離
    dist[src] = 0
    heap = [(0, src)]                             # 最小堆積：(距離, 點)，離起點最近的永遠在堆積頂端
    while heap:                                   # @loop 堆積裡還有候選的點
        d, u = heapq.heappop(heap)                # @pop 取出「目前離起點最近」的點
        if d > dist[u]:                           # @stale 這是舊紀錄（後來已經找到更短的路），略過
            continue
        for v, w in graph[u]:                     # @relax 試試看「經過 u」能不能讓鄰居 v 更近（鬆弛）
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))   # @push 更近了：把新的距離放進堆積
    return dist                                   # @done
