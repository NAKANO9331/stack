def permutations(nums):
    """全排列：每一層從「還沒用過」的數裡挑一個。"""
    res, path = [], []
    used = [False] * len(nums)

    def dfs():
        if len(path) == len(nums):                # @record 排滿了：收集
            res.append(path[:])
            return
        for i in range(len(nums)):                # @loop 每一層都從頭看起
            if used[i]:                           # @skip 這個數已經用過了
                continue
            used[i] = True                        # @choose 選它，並標記用過
            path.append(nums[i])
            dfs()                                 # @recurse 往下一層
            path.pop()                            # @undo 回溯：還原路徑與標記
            used[i] = False

    dfs()
    return res                                    # @done
