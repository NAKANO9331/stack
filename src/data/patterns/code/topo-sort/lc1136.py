from collections import deque


def minimum_semesters(n, relations):
    graph = [[] for _ in range(n + 1)]            # 課程編號 1 到 n
    indeg = [0] * (n + 1)
    for a, b in relations:                        # a 是 b 的先修課
        graph[a].append(b)
        indeg[b] += 1
    q = deque(i for i in range(1, n + 1) if indeg[i] == 0)
    semesters = done = 0
    while q:
        semesters += 1                            # 一整層（同一批可以修的課）= 一個學期
        for _ in range(len(q)):
            u = q.popleft()
            done += 1
            for v in graph[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
    return semesters if done == n else -1
