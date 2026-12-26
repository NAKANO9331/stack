def search_insert(nums, target):
    lo, hi = 0, len(nums)             # 答案可能是 len(nums)（比所有數都大，插在最後）
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] >= target:       # 判斷：>= target
            hi = mid
        else:
            lo = mid + 1
    return lo                         # 第一個 >= target 的位置，就是該插入的位置
