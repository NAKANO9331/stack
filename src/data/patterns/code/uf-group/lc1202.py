from collections import defaultdict


def smallest_string_with_swaps(s, pairs):
    parent = list(range(len(s)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in pairs:
        parent[find(a)] = find(b)
    groups = defaultdict(list)
    for i in range(len(s)):
        groups[find(i)].append(i)
    res = list(s)
    for idxs in groups.values():
        chars = sorted(res[i] for i in idxs)      # 組內位置本來就由小到大，字元也由小到大
        for i, c in zip(idxs, chars):
            res[i] = c
    return "".join(res)
