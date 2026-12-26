"""第 2 章：演算法策略（排序、分治）。"""
from .core import Rec, idx, lst, scenario


@scenario
def insertion_sort(nums=(5, 2, 4, 6, 1, 3)):
    r = Rec('insertion-sort', '插入排序：把下一張牌插進已排好的手牌', '深色是已排好的部分；藍色是正在往左找位置的數', cols=idx(len(nums)))
    a = list(nums)
    r.snap('第 0 個數自己就是排好的。', a, {0: 'done'})
    for i in range(1, len(a)):
        x = a[i]
        j = i - 1
        moved = []
        while j >= 0 and a[j] > x:
            a[j + 1] = a[j]
            moved.append(j)
            j -= 1
        a[j + 1] = x
        cls = {k: 'done' for k in range(i + 1)}
        cls[j + 1] = 'cur'
        msg = (f'拿起 {x}：左邊比它大的 {[a[k + 1] for k in moved]} 都往右移一格，{x} 放到索引 {j + 1}。'
               if moved else f'拿起 {x}：左邊沒有比它大的，留在原位。')
        r.snap(msg, a, cls, {'i': i})
    r.result = {'sorted': a}
    r.snap('全部插入完成。最好情況（本來就排好）O(n)，最壞（反過來）O(n²)。', a, {k: 'hit' for k in range(len(a))})
    return r


@scenario
def merge_sort(nums=(38, 27, 43, 3, 9, 82, 10, 5)):
    n = len(nums)
    r = Rec('merge-sort', '合併排序：每一層把相鄰的兩段合併', '同顏色是同一段；每一層段長加倍，共 log n 層，每層 O(n)', cols=idx(n))
    a = list(nums)
    width = 1
    r.snap('一開始每個數自己是一段（長度 1 的段一定是排好的）。', a, {k: f'g{k % 6}' for k in range(n)})
    while width < n:
        for lo in range(0, n, 2 * width):
            mid = min(lo + width, n)
            hi = min(lo + 2 * width, n)
            left, right = a[lo:mid], a[mid:hi]
            i = j = 0
            out = []
            while i < len(left) and j < len(right):
                if left[i] <= right[j]:
                    out.append(left[i])
                    i += 1
                else:
                    out.append(right[j])
                    j += 1
            out += left[i:] + right[j:]
            a[lo:hi] = out
        width *= 2
        groups = {k: f'g{(k // width) % 6}' for k in range(n)}
        r.snap(f'合併成長度 {width} 的段：每次比較兩段最前面的數，小的先放。', a, groups)
    r.result = {'sorted': a}
    r.snap('只剩一段，排序完成。合併排序永遠是 O(n log n)，而且是穩定的。', a, {k: 'hit' for k in range(n)})
    return r
