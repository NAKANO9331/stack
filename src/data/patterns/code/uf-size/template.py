def largest_component(n, edges):
    """n 個點、一些邊：最大的連通分量有幾個點？"""
    parent = list(range(n))
    size = [1] * n                                # size[r]：以 r 為根的這一組有幾個點

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    best = 1
    for a, b in edges:                            # @loop 依序看每一條邊
        ra, rb = find(a), find(b)                 # @find 兩端各自找到根
        if ra != rb:                              # @check 不在同一組才需要合併
            if size[ra] < size[rb]:
                ra, rb = rb, ra                   # 讓比較大的當根（按大小合併，樹比較矮）
            parent[rb] = ra                       # @union 小的掛到大的底下
            size[ra] += size[rb]                  # @size 新的一組大小 = 兩組大小相加
            best = max(best, size[ra])
    return best                                   # @done
