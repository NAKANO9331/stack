from math import ceil


def min_eating_speed(piles, h):
    lo, hi = 1, max(piles) + 1
    while lo < hi:
        mid = (lo + hi) // 2
        if sum(ceil(p / mid) for p in piles) <= h:   # 可行：速度 mid 吃得完
            hi = mid
        else:
            lo = mid + 1
    return lo
