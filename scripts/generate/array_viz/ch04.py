"""第 4 章：二分搜尋。"""
from .core import Rec, idx, lst, scenario


@scenario
def binary_lower_bound(nums=(1, 3, 3, 5, 5, 7, 9, 11), target=5):
    r = Rec('binary-lower-bound', '二分搜尋：第一個 ≥ target 的位置', f'target = {target}；虛線格已被排除，答案一定在 [lo, hi) 裡',
            cols=idx(len(nums)) + ['n'])
    a = [str(x) for x in nums] + ['']
    lo, hi = 0, len(nums)
    gone = {}
    r.snap(f'搜尋範圍是左閉右開的 [lo, hi) = [0, {hi})。hi = n 代表「可能所有數都 < target」。', a, dict(gone), {'lo': lo, 'hi': hi})
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            r.snap(f'mid = {mid}，nums[{mid}] = {nums[mid]} < {target}：mid 和它左邊都太小，答案在 mid 右邊，lo = mid + 1。', a,
                   gone | {mid: 'cur'}, {'lo': lo, 'mid': mid, 'hi': hi})
            for i in range(lo, mid + 1):
                gone[i] = 'rej'
            lo = mid + 1
        else:
            r.snap(f'mid = {mid}，nums[{mid}] = {nums[mid]} ≥ {target}：mid 可能就是答案，但左邊也許還有，hi = mid（保留 mid）。', a,
                   gone | {mid: 'cur'}, {'lo': lo, 'mid': mid, 'hi': hi})
            for i in range(mid + 1, hi):
                gone[i] = 'rej'
            hi = mid
    r.result = {'index': lo}
    r.snap(f'lo == hi = {lo}，範圍空了：第一個 ≥ {target} 的位置是 {lo}。', a, gone | ({lo: 'hit'} if lo < len(nums) else {}),
           {'lo': lo, 'hi': hi})
    return r


@scenario
def binary_answer(piles=(3, 6, 7, 11), h=8):
    top = max(piles)
    r = Rec('binary-answer', '二分答案：Koko 吃香蕉的最小速度', f'格子是候選速度 1~{top}；綠色可行、虛線不可行。可行性是單調的',
            cols=[str(v) for v in range(1, top + 1)])
    cells = ['?'] * top
    status = {}

    def hours(k):
        return sum((p + k - 1) // k for p in piles)

    lo, hi = 1, top
    r.snap(f'香蕉堆積 {list(piles)}，{h} 小時內要吃完。速度越快越容易吃完：速度 k 可行，比 k 快的也一定可行。', cells, {}, {'lo': lo - 1, 'hi': hi - 1})
    while lo < hi:
        mid = (lo + hi) // 2
        need = hours(mid)
        cells[mid - 1] = str(need)
        if need <= h:
            r.snap(f'試速度 {mid}：要 {need} 小時 ≤ {h}，可行。答案 ≤ {mid}，hi = {mid}。（格子裡是需要的小時數）', cells,
                   status | {mid - 1: 'cur'}, {'lo': lo - 1, 'mid': mid - 1, 'hi': hi - 1})
            for v in range(mid, hi + 1):
                status[v - 1] = 'hit'
            hi = mid
        else:
            r.snap(f'試速度 {mid}：要 {need} 小時 > {h}，太慢。答案 > {mid}，lo = {mid + 1}。', cells,
                   status | {mid - 1: 'cur'}, {'lo': lo - 1, 'mid': mid - 1, 'hi': hi - 1})
            for v in range(lo, mid + 1):
                status[v - 1] = 'rej'
            lo = mid + 1
    cells[lo - 1] = str(hours(lo))
    r.result = {'speed': lo}
    r.snap(f'lo == hi = {lo}：最小可行速度是 {lo}（需要 {hours(lo)} 小時）。只試了 {sum(1 for c in cells if c != "?") } 個速度，而不是全部 {top} 個。',
           cells, status | {lo - 1: 'hit'}, {'ans': lo - 1})
    return r


@scenario
def quickselect_partition(nums=(7, 2, 9, 4, 1, 8, 3), k=3):
    """找第 k 小（k 從 1 開始）：每次用最後一個數當 pivot 做 Lomuto 分割。"""
    r = Rec('quickselect', '快速選擇：每次分割只往一邊走', f'找第 {k} 小的數；分割後 pivot 落在最終位置，只需要處理含第 {k} 小的那一側',
            cols=idx(len(nums)))
    a = list(nums)
    target = k - 1
    lo, hi = 0, len(a) - 1
    r.snap(f'要找的是排序後索引 {target} 的數。', a, {}, {'lo': lo, 'hi': hi})
    while True:
        pivot = a[hi]
        i = lo
        for j in range(lo, hi):
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        out = {x: 'rej' for x in range(len(a)) if x < lo or x > hi}
        side = {x: 'win' for x in range(lo, i)} | {x: 'g2' for x in range(i + 1, hi + 1)}
        r.snap(f'以 {pivot} 當 pivot 分割 [{lo}, {hi}]：比它小的放左邊（藍），其餘放右邊（橘），pivot 落在索引 {i}。', a,
               out | side | {i: 'done'}, {'lo': lo, 'p': i, 'hi': hi})
        if i == target:
            r.result = {'value': a[i]}
            r.snap(f'pivot 的位置剛好是 {target}，第 {k} 小的數就是 {a[i]}。', a, out | {i: 'hit'}, {'p': i})
            return r
        if i < target:
            r.snap(f'{i} < {target}：答案在 pivot 右邊，左邊整段不用再看。', a, out | {x: 'rej' for x in range(lo, i + 1)}, {'lo': i + 1, 'hi': hi})
            lo = i + 1
        else:
            r.snap(f'{i} > {target}：答案在 pivot 左邊，右邊整段不用再看。', a, out | {x: 'rej' for x in range(i, hi + 1)}, {'lo': lo, 'hi': i - 1})
            hi = i - 1
