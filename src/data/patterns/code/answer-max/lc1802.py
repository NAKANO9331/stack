def max_value(n, index, max_sum):
    def side(x, cnt):                   # 一側 cnt 個數：x-1, x-2, ... 最低降到 1
        if x - 1 >= cnt:
            return cnt * ((x - 1) + (x - cnt)) // 2
        return (x - 1) * x // 2 + (cnt - (x - 1))   # 先降到 1，剩下的位置全放 1

    def cost(x):                        # 把 index 放 x 時，整個陣列至少需要的總和
        return x + side(x, index) + side(x, n - index - 1)

    lo, hi = 1, max_sum + 1
    while lo < hi:
        mid = (lo + hi) // 2
        if cost(mid) > max_sum:         # 不可行：總和超過上限
            hi = mid
        else:
            lo = mid + 1
    return lo - 1
