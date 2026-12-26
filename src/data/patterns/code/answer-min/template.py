from math import ceil


def min_eating_speed(piles, h):
    """二分答案・最小化：最小的速度，讓珂珂在 h 小時內吃完（LC 875）。

    速度越大越容易吃完，所以「是否可行」先 False 後 True。
    """
    lo, hi = 1, max(piles) + 1            # 候選速度 1..max(piles)；多一格 hi 當哨兵
    while lo < hi:                        # @loop 候選速度 [lo, hi) 還沒空
        mid = (lo + hi) // 2              # @mid 試試看速度 mid
        hours = sum(ceil(p / mid) for p in piles)
        if hours <= h:                    # @check 夠快：速度 mid 可行
            hi = mid                      # @right 可行：答案在 mid 或更小
        else:
            lo = mid + 1                  # @left 不可行：mid 和更小的都不行
    return lo                             # @done 最小的可行速度
