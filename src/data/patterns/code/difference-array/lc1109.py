def corp_flight_bookings(bookings, n):
    diff = [0] * (n + 1)
    for first, last, seats in bookings:            # 航班編號從 1 開始，要換成索引 first - 1
        diff[first - 1] += seats
        diff[last] -= seats                        # last 是 1-indexed 的最後一班，索引 last 就是它的下一個
    res = []
    cur = 0
    for i in range(n):
        cur += diff[i]
        res.append(cur)
    return res
