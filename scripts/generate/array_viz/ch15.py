"""第 15 章：子集合列舉（逐步擴增、Gray code）。"""
from .core import Rec, lst, scenario


def fmt(sub):
    return '{' + ','.join(map(str, sub)) + '}'


@scenario
def subsets_cascade(nums=(1, 2, 3)):
    n = len(nums)
    total = 1 << n
    r = Rec('subsets-cascade', '逐步擴增：每多一個數，子集合數量加倍', '舊的子集合原封不動保留；新的子集合 = 每個舊子集合再加上這個數',
            cols=[str(i) for i in range(total)])
    res = [[]]

    def cells():
        return [fmt(s) for s in res] + [''] * (total - len(res))
    r.snap('一開始只有空集合。', cells(), {0: 'done'})
    for x in nums:
        old = len(res)
        res += [s + [x] for s in res]
        r.snap(f'加入 {x}：複製前 {old} 個子集合、各自加上 {x}，變成 {len(res)} 個。', cells(),
               {i: 'done' for i in range(old)} | {i: 'win' for i in range(old, len(res))})
    r.result = {'subsets': res}
    r.snap(f'共 2^{n} = {total} 個子集合。總共複製的元素數是 n·2^(n−1)，所以時間 O(n·2^n)。', cells(), {i: 'hit' for i in range(total)})
    return r


@scenario
def gray_code(n=3):
    total = 1 << n
    r = Rec('gray-code', 'Gray code：相鄰的子集合只差一個元素', f'第 i 個子集合的遮罩是 i ^ (i >> 1)；每一步只加入或移除一個數',
            rows=[f'第 {i} 個' for i in range(total)], cols=[f'元素 {n - 1 - b}' for b in range(n)] + ['子集合'])
    grid = [[''] * (n + 1) for _ in range(total)]
    codes = []
    prev = 0
    for i in range(total):
        g = i ^ (i >> 1)
        codes.append(g)
        grid[i] = [str(g >> (n - 1 - b) & 1) for b in range(n)] + [fmt([e for e in range(n) if g >> e & 1])]
        changed = (g ^ prev).bit_length() - 1
        if i == 0:
            msg = '第 0 個：遮罩 000，空集合。'
            cls = {(0, n): 'done'}
        else:
            act = '加入' if g >> changed & 1 else '移除'
            msg = f'第 {i} 個：{i} ^ ({i} >> 1) = {g}。和上一個只差第 {changed} 位：{act}元素 {changed}。'
            cls = {(i, n - 1 - changed): 'cur', (i, n): 'win'}
        r.snap(msg, [row[:] for row in grid], cls)
        prev = g
    r.result = {'codes': codes}
    r.snap('所有 2^n 個子集合各出現一次，每一步只改變一個元素：可以 O(1) 更新「目前子集合的和」等資訊。', grid, {(i, n): 'hit' for i in range(total)})
    return r
