def check_if_prerequisite(num_courses, prerequisites, queries):
    n = num_courses
    reach = [[False] * n for _ in range(n)]       # reach[i][j]：i 是不是 j 的（直接或間接）先修課
    for a, b in prerequisites:
        reach[a][b] = True
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if reach[i][k] and reach[k][j]:   # 把「相加取最小」換成「且／或」，就是傳遞閉包
                    reach[i][j] = True
    return [reach[a][b] for a, b in queries]
