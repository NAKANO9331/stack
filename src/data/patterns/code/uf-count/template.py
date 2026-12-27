def count_components(n, edges):
    """n 個點、一些邊：有幾個連通分量？"""
    parent = list(range(n))                       # parent[x]：x 的上一層；根的 parent 是自己

    def find(x):
        while parent[x] != x:                     # @find 一路往上，找到這一組的「根」
            parent[x] = parent[parent[x]]         # 路徑壓縮：跳過一層，之後查詢更快
            x = parent[x]
        return x

    count = n                                     # 一開始每個點各自一組
    for a, b in edges:                            # @loop 依序看每一條邊
        ra, rb = find(a), find(b)                 # @find 兩端各自找到自己的根
        if ra != rb:                              # @check 根不同，代表原本不在同一組
            parent[ra] = rb                       # @union 合併：把 ra 這組掛到 rb 底下
            count -= 1                            # 少了一組
    return count                                  # @done
