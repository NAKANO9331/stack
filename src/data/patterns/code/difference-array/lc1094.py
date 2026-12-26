def car_pooling(trips, capacity):
    diff = [0] * 1002                              # 座標 0..1000，再多留一格
    for passengers, start, end in trips:
        diff[start] += passengers                  # 在 start 上車
        diff[end] -= passengers                    # 在 end 下車（end 這站已經不在車上）
    cur = 0
    for d in diff:
        cur += d                                   # cur 就是這一站車上的人數
        if cur > capacity:
            return False
    return True
