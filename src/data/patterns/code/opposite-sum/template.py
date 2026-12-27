def two_sum_sorted(nums, target):
    """有序陣列中找兩數和等於 target，回傳兩個索引；找不到回傳 [-1, -1]。"""
    left, right = 0, len(nums) - 1
    while left < right:                       # @loop 兩端還沒碰頭
        s = nums[left] + nums[right]          # @calc 兩端的和
        if s == target:
            return [left, right]              # @found 找到了
        if s < target:
            left += 1                         # @left 和太小：左端換成更大的數
        else:
            right -= 1                        # @right 和太大：右端換成更小的數
    return [-1, -1]                           # @done 兩端碰頭了，沒有答案
