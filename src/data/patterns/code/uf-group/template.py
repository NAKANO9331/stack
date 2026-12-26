from collections import defaultdict


def smallest_string_with_swaps(s, pairs):
    """pairs 裡的位置可以任意交換：同一組的位置，可以把字元排成任何順序。"""
    parent = list(range(len(s)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in pairs:                            # @union 可以互換的位置，併成同一組
        parent[find(a)] = find(b)

    groups = defaultdict(list)
    for i in range(len(s)):                       # @group 依「根」把位置分組
        groups[find(i)].append(i)

    res = list(s)
    for idxs in groups.values():                  # @fill 每一組：字元排序後，依序放回組內的位置
        chars = sorted(res[i] for i in idxs)
        for i, c in zip(idxs, chars):
            res[i] = c
    return "".join(res)                           # @done
