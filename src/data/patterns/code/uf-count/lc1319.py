def make_connected(n, connections):
    if len(connections) < n - 1:                  # 邊不夠，怎麼接都接不起來
        return -1
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    count = n
    for a, b in connections:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            count -= 1
    return count - 1                              # c 個連通分量，需要 c - 1 條線去連它們
