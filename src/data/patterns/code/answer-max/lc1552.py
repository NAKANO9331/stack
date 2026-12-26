def max_distance(position, m):
    pos = sorted(position)

    def feasible(d):                    # 任兩球至少相距 d，能不能放下 m 顆
        count, last = 1, pos[0]
        for p in pos[1:]:
            if p - last >= d:
                count += 1
                last = p
        return count >= m

    lo, hi = 1, (pos[-1] - pos[0]) // (m - 1) + 1   # 最大可能的磁力 + 1 當哨兵（一定不可行）
    while lo < hi:
        mid = (lo + hi) // 2
        if not feasible(mid):           # 不可行：間距 mid 放不下 m 顆
            hi = mid
        else:
            lo = mid + 1
    return lo - 1
