def combine(n, k):
    res, path = [], []

    def dfs(start):
        if len(path) == k:                        # 選滿 k 個才收集
            res.append(path[:])
            return
        # 剪枝：剩下的數不夠湊滿 k 個，就不用往下了
        for i in range(start, n - (k - len(path)) + 2):
            path.append(i)
            dfs(i + 1)
            path.pop()

    dfs(1)
    return res
