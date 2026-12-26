class PrefixSum:
    """前綴和：s[i] = nums[0] + ... + nums[i-1]，所以 nums[l..r] 的和 = s[r+1] - s[l]。"""

    def __init__(self, nums):
        self.s = [0] * (len(nums) + 1)             # 多留一格 s[0] = 0，區間從 0 開始時不用特判
        for i, x in enumerate(nums):               # @loop 一格一格往右
            self.s[i + 1] = self.s[i] + x          # @build 前面的和加上這一格

    def query(self, left, right):
        return self.s[right + 1] - self.s[left]    # @query 閉區間 [left, right] 的和，一次減法
