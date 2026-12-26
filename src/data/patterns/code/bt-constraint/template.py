def total_n_queens(n):
    """N 個皇后互相不能攻擊（同欄、同斜線），有幾種擺法？一列放一個，逐列往下。"""
    cols, diag1, diag2 = set(), set(), set()      # 已被佔用的：欄、「\」斜線（r − c）、「/」斜線（r + c）
    count = 0

    def dfs(r):
        nonlocal count
        if r == n:                                # @record 每一列都放好了：一種擺法
            count += 1
            return
        for c in range(n):                        # @loop 第 r 列，逐欄嘗試
            if c in cols or r - c in diag1 or r + c in diag2:   # @check 會被攻擊嗎？
                continue
            cols.add(c)                           # @choose 放下皇后，並佔用欄與兩條斜線
            diag1.add(r - c)
            diag2.add(r + c)
            dfs(r + 1)                            # @recurse 往下一列
            cols.remove(c)                        # @undo 回溯：拿起皇后，釋放佔用
            diag1.remove(r - c)
            diag2.remove(r + c)

    dfs(0)
    return count                                  # @done
