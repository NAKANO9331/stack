from math import isqrt


def judge_square_sum(c):
    left, right = 0, isqrt(c)                 # 候選的 a、b 都在 0..√c，天生遞增
    while left <= right:
        s = left * left + right * right
        if s == c:
            return True
        if s < c:
            left += 1
        else:
            right -= 1
    return False
