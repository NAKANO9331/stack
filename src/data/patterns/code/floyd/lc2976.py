def minimum_cost(source, target, original, changed, cost):
    INF = float("inf")
    d = [[INF] * 26 for _ in range(26)]           # 26 個小寫字母當作 26 個點
    for i in range(26):
        d[i][i] = 0
    for a, b, c in zip(original, changed, cost):
        x, y = ord(a) - 97, ord(b) - 97
        d[x][y] = min(d[x][y], c)
    for k in range(26):
        for i in range(26):
            for j in range(26):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    total = 0
    for a, b in zip(source, target):
        c = d[ord(a) - 97][ord(b) - 97]
        if c == INF:
            return -1
        total += c
    return total
