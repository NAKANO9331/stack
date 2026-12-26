class NumArray:
    def __init__(self, nums):
        self.s = [0] * (len(nums) + 1)
        for i, x in enumerate(nums):
            self.s[i + 1] = self.s[i] + x

    def sumRange(self, left, right):
        return self.s[right + 1] - self.s[left]
