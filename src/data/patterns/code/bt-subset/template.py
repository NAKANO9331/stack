def subsets(nums):
    """所有子集合：每個節點的 path 都是一個答案。"""
    res, path = [], []

    def dfs(start):
        res.append(path[:])                       # @record 目前的路徑就是一個子集合（要複製一份）
        for i in range(start, len(nums)):         # @loop 只能選 start 之後的數，所以不會選到重複的組合
            path.append(nums[i])                  # @choose 選它
            dfs(i + 1)                            # @recurse 往下一層：下一個數只能從 i + 1 開始
            path.pop()                            # @undo 回溯：把它拿掉，換下一個

    dfs(0)
    return res                                    # @done
