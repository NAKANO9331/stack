"""第 11 章：進階資料結構（前綴和、差分、堆積的陣列表示、樹狀陣列）。"""
import heapq

from .core import Rec, idx, lst, scenario


@scenario
def prefix_sum(nums=(3, 1, 4, 1, 5, 9, 2), queries=((1, 4), (3, 6), (0, 2))):
    n = len(nums)
    r = Rec('prefix-sum', '前綴和：任意區間和都是兩個數相減', 'prefix[i] = 前 i 個數的和；區間 [l, r] 的和 = prefix[r + 1] − prefix[l]',
            rows=['nums', 'prefix'], cols=[str(i) for i in range(n + 1)])
    top = [str(x) for x in nums] + ['']
    pre = [0] * (n + 1)
    shown = ['0'] + ['·'] * n
    r.snap('prefix 比 nums 多一格：prefix[0] = 0 代表「一個數都不拿」。', [top, shown], {(1, 0): 'done'})
    for i in range(n):
        pre[i + 1] = pre[i] + nums[i]
        shown[i + 1] = str(pre[i + 1])
        r.snap(f'prefix[{i + 1}] = prefix[{i}] + nums[{i}] = {pre[i]} + {nums[i]} = {pre[i + 1]}。', [top, shown],
               {(1, i): 'win', (0, i): 'win', (1, i + 1): 'cur'})
    answers = []
    for lo, hi in queries:
        s = pre[hi + 1] - pre[lo]
        answers.append(s)
        r.snap(f'查詢 [{lo}, {hi}]：prefix[{hi + 1}] − prefix[{lo}] = {pre[hi + 1]} − {pre[lo]} = {s}。O(1)，不用一個一個加。', [top, shown],
               {(0, i): 'win' for i in range(lo, hi + 1)} | {(1, hi + 1): 'hit', (1, lo): 'rej'})
    r.result = {'prefix': pre, 'answers': answers}
    return r


@scenario
def diff_array(n=8, updates=((1, 4, 3), (3, 6, 2), (0, 2, -1))):
    r = Rec('diff-array', '差分陣列：區間加值只改兩格', 'diff[l] += v、diff[r + 1] −= v；最後做一次前綴和就得到結果',
            rows=['diff', '結果'], cols=[str(i) for i in range(n + 1)])
    diff = [0] * (n + 1)
    r.snap(f'長度 {n} 的陣列一開始全是 0。diff 多開一格，r + 1 = n 時也有地方放。', [[str(x) for x in diff], ['·'] * (n + 1)], {})
    for lo, hi, v in updates:
        diff[lo] += v
        diff[hi + 1] -= v
        r.snap(f'把 [{lo}, {hi}] 每個數加 {v}：只要 diff[{lo}] += {v}、diff[{hi + 1}] −= {v}。', [[str(x) for x in diff], ['·'] * (n + 1)],
               {(0, lo): 'cur', (0, hi + 1): 'cur'})
    res, run = [], 0
    for i in range(n):
        run += diff[i]
        res.append(run)
        r.snap(f'前綴和：結果[{i}] = diff[0..{i}] 的和 = {run}。', [[str(x) for x in diff], [str(x) for x in res] + ['·'] * (n + 1 - len(res))],
               {(0, j): 'win' for j in range(i + 1)} | {(1, i): 'cur'})
    r.result = {'result': res}
    r.snap(f'完成：{res}。不論有幾次區間更新，最後只要 O(n) 還原一次。', [[str(x) for x in diff], [str(x) for x in res] + ['']],
           {(1, j): 'hit' for j in range(n)})
    return r


@scenario
def heap_ops(pushes=(5, 3, 8, 1, 9, 2), pops=2):
    r = Rec('heap-array', '最小堆積：用陣列存的完全二元樹', '索引 i 的子節點是 2i+1、2i+2，父節點是 (i−1)//2；每個父節點都 ≤ 子節點',
            cols=idx(len(pushes)))
    h = []

    def cells():
        return [str(x) for x in h] + [''] * (len(pushes) - len(h))
    for x in pushes:
        h.append(x)
        i = len(h) - 1
        path = [i]
        while i > 0 and h[(i - 1) // 2] > h[i]:
            p = (i - 1) // 2
            h[p], h[i] = h[i], h[p]
            i = p
            path.append(i)
        r.snap(f'push {x}：放到最後，再和父節點比較，比父節點小就往上換（上浮），經過索引 {path}。', cells(),
               {j: 'win' for j in path} | {i: 'cur'}, {'新': i})
    out = []
    for _ in range(pops):
        top = h[0]
        out.append(top)
        last = h.pop()
        path = []
        if h:
            h[0] = last
            i = 0
            path.append(0)
            while True:
                c = 2 * i + 1
                if c >= len(h):
                    break
                if c + 1 < len(h) and h[c + 1] < h[c]:
                    c += 1
                if h[c] >= h[i]:
                    break
                h[c], h[i] = h[i], h[c]
                i = c
                path.append(i)
        r.snap(f'pop：取走堆積頂端 {top}，把最後一個數 {last} 移到頂端，再和較小的子節點交換（下沉），經過索引 {path}。', cells(),
               {j: 'win' for j in path}, {}, [lst('已取出', out)])
    r.result = {'popped': out, 'heap': list(h)}
    r.snap(f'取出的順序 {out} 一定由小到大；剩下的陣列 {h} 仍然滿足堆積的性質。', cells(), {0: 'hit'} if h else {}, {}, [lst('已取出', out)])
    return r


@scenario
def fenwick(nums=(5, 2, 9, -3, 5, 20, 10, -7), query=7):
    n = len(nums)
    r = Rec('fenwick', '樹狀陣列：前綴和查詢跳 log n 步', 'tree[i] 管 (i − lowbit(i), i] 這一段；查詢時 i −= lowbit(i) 一路往左跳',
            rows=['nums', 'tree', '管的範圍'], cols=[str(i) for i in range(1, n + 1)])
    tree = [0] * (n + 1)
    for i, x in enumerate(nums, start=1):
        j = i
        while j <= n:
            tree[j] += x
            j += j & -j
    ranges = [f'{i - (i & -i) + 1}~{i}' for i in range(1, n + 1)]
    rows = [[str(x) for x in nums], [str(tree[i]) for i in range(1, n + 1)], ranges]
    r.snap('樹狀陣列從 1 開始編號。lowbit(i) = i & −i 是 i 最低位的 1；tree[i] 存的是長度 lowbit(i) 的一段的和。', rows,
           {(2, i - 1): 'win' for i in range(1, n + 1) if i & -i == i})
    i, total, visited = query, 0, []
    while i > 0:
        total += tree[i]
        visited.append(i)
        lo = i - (i & -i) + 1
        r.snap(f'查前 {query} 個的和：加上 tree[{i}]（管 {lo}~{i}）= {tree[i]}，累計 {total}；i −= lowbit({i}) = {i & -i}，跳到 {i - (i & -i)}。',
               rows, {(1, j - 1): 'done' for j in visited} | {(0, k - 1): 'win' for k in range(lo, i + 1)} | {(1, i - 1): 'cur'})
        i -= i & -i
    r.result = {'sum': total}
    r.snap(f'i = 0，結束。前 {query} 個數的和是 {total}，只加了 {len(visited)} 格（{visited}）。', rows,
           {(1, j - 1): 'hit' for j in visited} | {(0, k): 'win' for k in range(query)})
    return r
