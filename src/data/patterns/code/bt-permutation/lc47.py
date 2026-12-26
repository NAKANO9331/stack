def permute_unique(nums):
    nums = sorted(nums)                           # 先排序，讓相同的數相鄰
    res, path = [], []
    used = [False] * len(nums)

    def dfs():
        if len(path) == len(nums):
            res.append(path[:])
            return
        for i in range(len(nums)):
            if used[i]:
                continue
            # 去重：相同的數，規定只能「依序」使用；前一個還沒用，就不能先用後一個
            if i > 0 and nums[i] == nums[i - 1] and not used[i - 1]:
                continue
            used[i] = True
            path.append(nums[i])
            dfs()
            path.pop()
            used[i] = False

    dfs()
    return res
