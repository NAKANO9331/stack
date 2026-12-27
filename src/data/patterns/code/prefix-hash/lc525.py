def find_max_length(nums):
    first = {0: -1}                                # 前綴和 -> 第一次出現的索引；空前綴在 -1
    s = best = 0
    for i, x in enumerate(nums):
        s += 1 if x == 1 else -1                   # 把 0 當成 -1：0 和 1 一樣多 = 和為 0
        if s in first:
            best = max(best, i - first[s])         # 要最長，所以只記第一次出現的位置
        else:
            first[s] = i
    return best
