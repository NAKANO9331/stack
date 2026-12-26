def ship_within_days(weights, days):
    def feasible(cap):                  # 載重 cap，能不能在 days 天內運完
        need, load = 1, 0
        for w in weights:
            if load + w > cap:          # 放不下了，換新的一天
                need += 1
                load = 0
            load += w
        return need <= days

    lo, hi = max(weights), sum(weights) + 1   # 至少要載得動最重的一件；一天全運完是上限
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
