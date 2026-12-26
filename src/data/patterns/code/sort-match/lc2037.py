def min_moves_to_seat(seats, students):
    # 兩邊都排序後，一對一配對（第 i 小的人坐第 i 小的座位）總移動距離最小
    return sum(abs(a - b) for a, b in zip(sorted(seats), sorted(students)))
