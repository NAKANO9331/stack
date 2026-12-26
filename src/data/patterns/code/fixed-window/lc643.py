def find_max_average(nums, k):
    window = sum(nums[:k])            # 先建立第一個視窗
    best = window
    for right in range(k, len(nums)):
        window += nums[right]         # 右端進
        window -= nums[right - k]     # 左端出
        best = max(best, window)
    return best / k
