def find_min_arrow_shots(points):
    points = sorted(points, key=lambda x: x[1])   # 依結束位置排序
    arrows, end = 0, float("-inf")
    for s, e in points:
        if s > end:                               # 氣球「碰到」也算被射爆，所以重疊的條件是 s <= end（嚴格大於才要新箭）
            arrows += 1
            end = e                               # 箭射在這個氣球的右端，能射到最多後面的氣球
    return arrows
