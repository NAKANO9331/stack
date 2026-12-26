def find_longest_chain(pairs):
    pairs = sorted(pairs, key=lambda x: x[1])
    end, count = float("-inf"), 0
    for a, b in pairs:
        if a > end:                               # 數對鏈要求嚴格大於
            count += 1
            end = b
    return count
