def num_subarray_product_less_than_k(nums, k):
    if k <= 1:
        return 0
    product = 1                       # 視窗內的乘積
    left = total = 0
    for right, x in enumerate(nums):
        product *= x                  # 右端進
        while product >= k:           # 乘積太大 = 不合法
            product //= nums[left]    # 左端出
            left += 1
        total += right - left + 1     # 以 right 結尾的合法子陣列個數
    return total
