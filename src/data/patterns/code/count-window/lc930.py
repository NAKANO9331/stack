def num_subarrays_with_sum(nums, goal):
    def at_most(g):                   # 和「不超過」g 的子陣列個數
        if g < 0:
            return 0
        total = left = 0
        window = 0
        for right, x in enumerate(nums):
            window += x               # 右端進
            while window > g:         # 太大 = 不合法
                window -= nums[left]  # 左端出
                left += 1
            total += right - left + 1
        return total
    # 恰好 goal = 至多 goal - 至多 (goal-1)
    return at_most(goal) - at_most(goal - 1)
