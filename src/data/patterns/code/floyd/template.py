def floyd(n, edges):
    """所有點對之間的最短距離。edges 的每一項是 (u, v, w)（有向）；到不了就是無限大。"""
    INF = float("inf")
    d = [[INF] * n for _ in range(n)]             # d[i][j]：目前已知，i 到 j 的最短距離
    for i in range(n):
        d[i][i] = 0                               # @init 自己到自己是 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)                 # @init 直接相連的邊
    for k in range(n):                            # @loop 允許「中轉站」逐個加入：第 k 輪，可以經過 0 到 k
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:   # @relax 經過 k 轉一下，會不會比較近？
                    d[i][j] = d[i][k] + d[k][j]   # @relax
    return d                                      # @done
