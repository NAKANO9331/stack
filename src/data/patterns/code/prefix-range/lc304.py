class NumMatrix:
    def __init__(self, matrix):
        m, n = len(matrix), len(matrix[0])
        # s[i][j] = 左上角到 (i-1, j-1) 這個長方形的和
        self.s = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m):
            for j in range(n):
                self.s[i + 1][j + 1] = self.s[i][j + 1] + self.s[i + 1][j] - self.s[i][j] + matrix[i][j]

    def sumRegion(self, r1, c1, r2, c2):
        s = self.s
        return s[r2 + 1][c2 + 1] - s[r1][c2 + 1] - s[r2 + 1][c1] + s[r1][c1]   # 大的減掉上面與左邊，再補回多減的角落
