def smallest_equivalent_string(s1, s2, base_str):
    parent = list(range(26))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in zip(s1, s2):
        ra, rb = find(ord(a) - 97), find(ord(b) - 97)
        if ra < rb:
            parent[rb] = ra                       # 永遠讓「字典序較小」的當根
        else:
            parent[ra] = rb
    return "".join(chr(find(ord(c) - 97) + 97) for c in base_str)
