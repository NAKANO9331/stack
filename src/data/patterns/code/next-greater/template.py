def next_greater(nums):
    """每個位置右邊第一個比它大的數的索引；沒有就是 -1。"""
    ans = [-1] * len(nums)
    stack = []                                    # 存索引；對應的值由底到頂遞減
    for i, x in enumerate(nums):                  # @loop 依序看每個數
        while stack and nums[stack[-1]] < x:      # @check x 比堆疊頂端大：x 就是堆疊頂端的「下一個更大」
            j = stack.pop()                       # @pop 堆疊頂端找到答案了，彈出
            ans[j] = i                            # @record 記下答案
        stack.append(i)                           # @push x 自己開始等它的下一個更大
    return ans                                    # @done 還留在堆疊裡的，右邊沒有更大的數
