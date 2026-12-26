def find_cheapest_price(n, flights, src, dst, k):
    """最多經過 k 個中轉站（也就是最多搭 k + 1 班），從 src 到 dst 最便宜多少？"""
    INF = float("inf")
    dist = [INF] * n                              # dist[x]：目前輪數內，到 x 的最小花費
    dist[src] = 0
    for _ in range(k + 1):                        # @round 每一輪，最多多搭一班
        nxt = dist[:]                             # @copy 複製一份：這一輪只能用「上一輪」的結果
        for u, v, w in flights:                   # @relax 每一條邊都試一次
            if dist[u] + w < nxt[v]:
                nxt[v] = dist[u] + w
        dist = nxt                                # @commit 這一輪結束，更新
    return -1 if dist[dst] == INF else dist[dst]  # @done
