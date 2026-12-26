"""第 13 章：貪心（區間排程、跳躍遊戲、分糖果、A* 網格搜尋）。"""
import heapq

from .core import Rec, idx, lst, scenario


@scenario
def interval_schedule(intervals=((1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (6, 10), (8, 11), (2, 12), (10, 12))):
    T = max(e for _, e in intervals)
    order = sorted(range(len(intervals)), key=lambda i: intervals[i][1])
    r = Rec('interval-schedule', '區間排程：每次選結束最早、且不衝突的區間', '每一列是一個區間（已按結束時間排序）；綠色是選中的，虛線是因衝突被跳過的',
            rows=[f'[{intervals[i][0]},{intervals[i][1]})' for i in order], cols=[str(t) for t in range(T)])
    grid = [['' for _ in range(T)] for _ in order]
    for row, i in enumerate(order):
        s, e = intervals[i]
        for t in range(s, e):
            grid[row][t] = '■'
    status = {}

    def cls(cur_row=None):
        c = {}
        for row, st in status.items():
            s, e = intervals[order[row]]
            for t in range(s, e):
                c[(row, t)] = st
        if cur_row is not None:
            s, e = intervals[order[cur_row]]
            for t in range(s, e):
                c[(cur_row, t)] = 'cur'
        return c
    r.snap('先把區間按「結束時間」由小到大排序。結束得越早，留給後面的時間就越多。', grid, {})
    chosen, last_end = [], float('-inf')
    for row, i in enumerate(order):
        s, e = intervals[i]
        if s >= last_end:
            status[row] = 'hit'
            chosen.append(intervals[i])
            msg = f'[{s},{e}) 的開始 {s} ≥ 上一個選中區間的結束 {last_end if last_end != float("-inf") else "−∞"}，不衝突：選它，結束時間更新成 {e}。'
            last_end = e
        else:
            status[row] = 'rej'
            msg = f'[{s},{e}) 的開始 {s} < {last_end}，和已選的區間衝突：跳過。'
        r.snap(msg, grid, cls(row), {}, [lst('已選', [f'[{a},{b})' for a, b in chosen])])
    r.result = {'chosen': chosen}
    r.snap(f'最多可以選 {len(chosen)} 個互不重疊的區間。被跳過的區間數 {len(intervals) - len(chosen)} 就是 435 題的答案。', grid, cls(), {},
           [lst('已選', [f'[{a},{b})' for a, b in chosen])])
    return r


@scenario
def jump_game(nums=(2, 3, 1, 1, 4, 2, 1, 3, 1)):
    n = len(nums)
    r = Rec('jump-game', '跳躍遊戲 II：一層一層往外擴', '淺色是「跳 k 次能到的範圍」；在這個範圍裡找下一次能到的最遠位置',
            cols=idx(n))
    a = [str(x) for x in nums]
    jumps, end, far = 0, 0, 0
    lo = 0
    r.snap('從索引 0 出發，跳 0 次能到的範圍就是 [0, 0]。', a, {0: 'cur'}, {'end': 0})
    for i in range(n - 1):
        far = max(far, i + nums[i])
        if i == end:
            jumps += 1
            r.snap(f'掃完範圍 [{lo}, {end}]：裡面能跳到的最遠是 {far}。所以跳 {jumps} 次能到 [{end + 1}, {far}]。',
                   a, {k: 'done' for k in range(lo, end + 1)} | {k: 'win' for k in range(end + 1, min(far, n - 1) + 1)},
                   {'end': min(far, n - 1)}, [lst('跳躍次數', [jumps])])
            lo, end = end + 1, far
            if end >= n - 1:
                break
    r.result = {'jumps': jumps}
    r.snap(f'終點 {n - 1} 已經在範圍內，最少跳 {jumps} 次。每個位置只看一次，O(n)。', a, {n - 1: 'hit'}, {}, [lst('跳躍次數', [jumps])])
    return r


@scenario
def candy(ratings=(1, 3, 4, 5, 2, 1, 2, 2, 3)):
    n = len(ratings)
    r = Rec('candy', '分糖果：左右各掃一次', '左→右保證「比左邊高就多拿」，右→左保證「比右邊高就多拿」；取兩者較大的',
            rows=['分數', '左→右', '右→左', '答案'], cols=idx(n))
    rt = [str(x) for x in ratings]
    left = [1] * n
    for i in range(1, n):
        if ratings[i] > ratings[i - 1]:
            left[i] = left[i - 1] + 1
    r.snap('左→右：每個人先拿 1 顆；分數比左邊高，就拿左邊 + 1。', [rt, [str(x) for x in left], [''] * n, [''] * n],
           {(1, i): 'win' for i in range(1, n) if ratings[i] > ratings[i - 1]})
    right = [1] * n
    for i in range(n - 2, -1, -1):
        if ratings[i] > ratings[i + 1]:
            right[i] = right[i + 1] + 1
    r.snap('右→左：分數比右邊高，就拿右邊 + 1。', [rt, [str(x) for x in left], [str(x) for x in right], [''] * n],
           {(2, i): 'win' for i in range(n - 1) if ratings[i] > ratings[i + 1]})
    ans = [max(a, b) for a, b in zip(left, right)]
    r.result = {'candies': ans, 'total': sum(ans)}
    r.snap(f'每個人取兩邊的較大值，兩個條件同時滿足，而且每個數都是必要的最小值。總共 {sum(ans)} 顆。',
           [rt, [str(x) for x in left], [str(x) for x in right], [str(x) for x in ans]],
           {(3, i): 'hit' for i in range(n)})
    return r


@scenario
def astar_grid(grid=('.......', '.#####.', '.....#.', '####.#.', '.......'), start=(4, 0), goal=(0, 6)):
    R, C = len(grid), len(grid[0])
    r = Rec('astar-grid', 'A* 搜尋：先展開 f = g + h 最小的格子', 'g 是已走的步數、h 是到終點的曼哈頓距離；格子裡顯示 f。深色是已展開，淺色是待展開',
            rows=[str(i) for i in range(R)], cols=[str(j) for j in range(C)])

    def h(p):
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1])
    walls = {(i, j) for i in range(R) for j in range(C) if grid[i][j] == '#'}
    cells = [['■' if (i, j) in walls else '' for j in range(C)] for i in range(R)]
    g = {start: 0}
    parent = {}
    pq = [(h(start), 0, start)]
    closed = set()
    cells[start[0]][start[1]] = str(h(start))

    def cls(cur=None, path=()):
        c = {p: 'rej' for p in walls}
        c.update({p: 'win' for p in g if p not in closed})
        c.update({p: 'done' for p in closed})
        c.update({p: 'hit' for p in path})
        if cur:
            c[cur] = 'cur'
        c.setdefault(goal, 'g1')
        return c
    r.snap(f'起點 {start}：g = 0、h = {h(start)}，f = {h(start)}。終點是 {goal}。', cells, cls(), {'S': start, 'G': goal})
    expanded = 0
    while pq:
        f, gc, p = heapq.heappop(pq)
        if p in closed or gc > g[p]:
            continue
        closed.add(p)
        expanded += 1
        if p == goal:
            break
        added = []
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0] + di, p[1] + dj)
            if 0 <= q[0] < R and 0 <= q[1] < C and q not in walls and gc + 1 < g.get(q, float('inf')):
                g[q] = gc + 1
                parent[q] = p
                heapq.heappush(pq, (gc + 1 + h(q), gc + 1, q))
                cells[q[0]][q[1]] = str(gc + 1 + h(q))
                added.append(q)
        r.snap(f'展開 {p}（f = {f} = g {gc} + h {f - gc}）。' + (f'鄰居 {added} 加入待展開。' if added else '沒有新的鄰居。'),
               cells, cls(p), {'S': start, 'G': goal}, [lst('已展開格數', [expanded])])
    path = [goal]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    r.result = {'dist': g[goal], 'expanded': expanded, 'path': path}
    total = R * C - len(walls)
    r.snap(f'展開到終點，最短距離 {g[goal]}。只展開了 {expanded} 格（可走的格子共 {total} 格）：h 引導搜尋往終點走。',
           cells, cls(None, path), {'S': start, 'G': goal}, [lst('已展開格數', [expanded])])
    return r
