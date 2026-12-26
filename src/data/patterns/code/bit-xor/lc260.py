def single_number_iii(nums):
    xor = 0
    for x in nums:
        xor ^= x                                  # 等於兩個落單的數 a ^ b
    low = xor & -xor                              # 取出 a 與 b 不同的其中一個位元（最右邊的 1）
    a = 0
    for x in nums:
        if x & low:                               # 依這一位元分成兩組：a 和 b 一定被分開，各組內再用 LC 136
            a ^= x
    return [a, xor ^ a]
