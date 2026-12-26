def combination_sum(candidates, target):
    candidates = sorted(candidates)
    res, path = [], []

    def dfs(start, remain):
        if remain == 0:
            res.append(path[:])
            return
        for i in range(start, len(candidates)):
            c = candidates[i]
            if c > remain:                        # 已排序：後面的更大，直接停止（剪枝）
                break
            path.append(c)
            dfs(i, remain - c)                    # 可以重複選：下一層仍從 i 開始
            path.pop()

    dfs(0, target)
    return res
