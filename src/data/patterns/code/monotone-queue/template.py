from collections import deque


def max_sliding_window(nums, k):
    """每個長度 k 的視窗的最大值（LC 239）。

    佇列存索引，對應的值由隊首到隊尾遞減：隊首永遠是視窗最大值。
    """
    dq = deque()
    ans = []
    for i, x in enumerate(nums):                  # @loop 右端 i 進視窗
        while dq and nums[dq[-1]] <= x:           # @check 隊尾比 x 小：它不可能再當最大值
            dq.pop()                              # @pop 從隊尾丟掉
        dq.append(i)                              # @push x 進隊尾
        if dq[0] <= i - k:
            dq.popleft()                          # @expire 隊首已經滑出視窗，從隊首丟掉
        if i >= k - 1:
            ans.append(nums[dq[0]])               # @record 視窗湊滿了，隊首就是最大值
    return ans                                    # @done
