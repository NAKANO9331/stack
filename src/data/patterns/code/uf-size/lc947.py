def remove_stones(stones):
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for r, c in stones:
        parent[find(r)] = find(~c)                # 列號與行號放進同一個並查集（行號取反避免撞號）
    components = len({find(x) for x in list(parent)})
    return len(stones) - components               # 每個連通分量，最後會留下一顆石頭
