def generate_parenthesis(n):
    res, path = [], []

    def dfs(open_, close):
        if len(path) == 2 * n:
            res.append("".join(path))
            return
        if open_ < n:                             # 左括號還沒用完，可以放
            path.append("(")
            dfs(open_ + 1, close)
            path.pop()
        if close < open_:                         # 右括號必須有對應的左括號才能放
            path.append(")")
            dfs(open_, close + 1)
            path.pop()

    dfs(0, 0)
    return res
