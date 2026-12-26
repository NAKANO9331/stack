def is_power_of_two(n):
    # 2 的冪的二進位只有一個 1：清掉它之後剛好變成 0
    return n > 0 and n & (n - 1) == 0
