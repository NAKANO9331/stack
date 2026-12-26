def single_non_duplicate(nums):
    lo, hi = 0, len(nums) // 2         # 以「對」為單位：第 k 對是 nums[2k], nums[2k+1]
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[2 * mid] != nums[2 * mid + 1]:   # 判斷：這一對已經被單獨的數弄歪了
            hi = mid
        else:
            lo = mid + 1                         # 這一對還是整齊的，單獨的數在右邊
    return nums[2 * lo]
