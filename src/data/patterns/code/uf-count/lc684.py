def find_redundant_connection(edges):
    parent = list(range(len(edges) + 1))          # 點編號從 1 開始

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra == rb:                              # 兩端已經連通：這條邊再加就會成環
            return [a, b]
        parent[ra] = rb
    return []
