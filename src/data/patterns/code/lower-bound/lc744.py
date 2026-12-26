def next_greatest_letter(letters, target):
    lo, hi = 0, len(letters)
    while lo < hi:
        mid = (lo + hi) // 2
        if letters[mid] > target:     # 判斷：嚴格大於 target（和 LC 35 只差一個符號）
            hi = mid
        else:
            lo = mid + 1
    return letters[lo % len(letters)]  # 都不比 target 大時，題目要求繞回第一個
