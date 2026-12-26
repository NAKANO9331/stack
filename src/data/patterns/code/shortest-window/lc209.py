def min_sub_array_len(target, nums):
    total = 0                         # 視窗內的和
    left = 0
    best = float('inf')
    for right, x in enumerate(nums):
        total += x                    # 右端進
        while total >= target:        # 夠大 = 合法，盡量縮
            best = min(best, right - left + 1)    # 縮之前先記錄
            total -= nums[left]       # 左端出
            left += 1
    return 0 if best == float('inf') else best
