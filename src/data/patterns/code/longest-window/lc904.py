def total_fruit(fruits):
    count = {}                        # 視窗內每種水果幾顆
    left = best = 0
    for right, x in enumerate(fruits):
        count[x] = count.get(x, 0) + 1            # 右端進
        while len(count) > 2:                     # 超過兩種 = 不合法
            y = fruits[left]
            count[y] -= 1                         # 左端出
            if count[y] == 0:
                del count[y]
            left += 1
        best = max(best, right - left + 1)
    return best
