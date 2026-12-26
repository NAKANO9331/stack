def single_number(nums):
    """每個數出現兩次，只有一個數出現一次，找出它。"""
    res = 0
    for x in nums:                                # @loop 依序看每個數
        res ^= x                                  # @xor 異或：x ^ x = 0、x ^ 0 = x，成對的數會互相抵消
    return res                                    # @done 剩下的就是落單的那個
