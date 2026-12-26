from collections import deque


def find_order(n, prerequisites):
    """n 門課，[a, b] 表示要先修 b 才能修 a。回傳一種修課順序；有環就回傳 []。"""
    graph = [[] for _ in range(n)]
    indeg = [0] * n                               # indeg[x]：還有幾門先修課沒修完
    for a, b in prerequisites:                    # @build 建圖：b → a，a 的入度 + 1
        graph[b].append(a)
        indeg[a] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)   # @init 沒有先修課的，可以馬上修
    order = []
    while q:                                      # @loop 還有「可以修」的課
        u = q.popleft()                           # @pop 取出一門，修掉它
        order.append(u)
        for v in graph[u]:                        # @relax u 修完了：依賴它的課，少一門未修的先修課
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)                       # @push 先修課全部修完，這門課也可以修了
    return order if len(order) == n else []       # @done 沒修完所有課，代表有環
