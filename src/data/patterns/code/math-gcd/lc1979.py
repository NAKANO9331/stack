def find_gcd(nums):
    a, b = max(nums), min(nums)
    while b:
        a, b = b, a % b
    return a                                      # 整個陣列的 gcd，只要看最大與最小的兩個
