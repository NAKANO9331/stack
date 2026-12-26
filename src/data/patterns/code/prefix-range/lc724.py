def pivot_index(nums):
    total = sum(nums)
    left = 0                                       # 目前位置左邊的和
    for i, x in enumerate(nums):
        if left == total - left - x:               # 左邊的和 == 右邊的和
            return i
        left += x
    return -1
