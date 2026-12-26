def single_number(nums):
    res = 0
    for x in nums:
        res ^= x
    return res
