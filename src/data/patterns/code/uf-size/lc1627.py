def are_connected(n, threshold, queries):
    parent = list(range(n + 1))                   # 城市編號 1 到 n

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for d in range(threshold + 1, n + 1):         # d 當作「公因數」
        for m in range(2 * d, n + 1, d):          # d 的倍數都和 d 相連
            parent[find(m)] = find(d)
    return [find(a) == find(b) for a, b in queries]
