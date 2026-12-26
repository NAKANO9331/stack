def exist(board, word):
    m, n = len(board), len(board[0])

    def dfs(i, j, k):
        if board[i][j] != word[k]:
            return False
        if k == len(word) - 1:
            return True
        ch = board[i][j]
        board[i][j] = "#"                         # 標記用過
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < m and 0 <= nj < n and dfs(ni, nj, k + 1):
                board[i][j] = ch
                return True
        board[i][j] = ch                          # 回溯：還原
        return False

    return any(dfs(i, j, 0) for i in range(m) for j in range(n))
