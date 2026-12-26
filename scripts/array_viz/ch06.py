"""第 6 章：堆疊與佇列（單調堆疊）。"""
from .core import Rec, idx, lst, scenario


@scenario
def monostack_next_greater(temps=(73, 74, 75, 71, 69, 72, 76, 73)):
    r = Rec('monostack-next-greater', '單調堆疊：每天要等幾天才會更暖', '堆疊裡是「還沒等到更暖的日子」，溫度由底到頂遞減；下面是答案',
            rows=['溫度', '答案'], cols=idx(len(temps)))
    t = list(temps)
    ans = [0] * len(t)
    shown = ['·'] * len(t)
    stack = []
    for i, x in enumerate(t):
        popped = []
        while stack and t[stack[-1]] < x:
            j = stack.pop()
            ans[j] = i - j
            shown[j] = str(ans[j])
            popped.append(j)
        cls = {(0, j): 'win' for j in stack} | {(0, i): 'cur'} | {(1, j): 'hit' for j in popped}
        if popped:
            msg = f'第 {i} 天 {x} 度，比堆疊頂端的 ' + '、'.join(f'第 {j} 天（{t[j]}）' for j in popped) + f' 都暖：它們的答案就是 {i} − j，彈出。'
        else:
            msg = f'第 {i} 天 {x} 度，沒有比堆疊頂端暖，直接推入。'
        stack.append(i)
        r.snap(msg + f' 然後把第 {i} 天推入堆疊。', [t, shown], cls, {'i': (0, i)},
               [lst('堆疊（底→頂，存索引）', stack), lst('對應溫度', [t[j] for j in stack])])
    for j in stack:
        shown[j] = '0'
    r.result = {'answer': ans}
    r.snap('掃描結束，堆疊裡剩下的日子之後都沒有更暖的天，答案是 0。每個索引只進出堆疊一次，O(n)。', [t, shown],
           {(1, j): 'hit' for j in range(len(t))}, {}, [lst('堆疊', stack)])
    return r


@scenario
def largest_rectangle(heights=(2, 1, 5, 6, 2, 3)):
    r = Rec('largest-rectangle', '單調堆疊：柱狀圖中最大的矩形', '彈出一根柱子時，它能往左右延伸的範圍就確定了',
            cols=idx(len(heights)) + ['哨兵'])
    h = list(heights) + [0]
    shown = [str(x) for x in h]
    stack, best, best_span = [], 0, (0, -1)
    for i, x in enumerate(h):
        while stack and h[stack[-1]] >= x:
            j = stack.pop()
            left = stack[-1] + 1 if stack else 0
            width = i - left
            area = h[j] * width
            if area > best:
                best, best_span = area, (left, i - 1)
            r.snap(f'第 {i} 根（高 {x}）不比第 {j} 根（高 {h[j]}）高：第 {j} 根往右只能到 {i - 1}，往左到 {left}（堆疊裡它下面那根的右邊），'
                   f'面積 {h[j]} × {width} = {area}。', shown,
                   {k: 'win' for k in range(left, i)} | {j: 'cur'}, {'i': i},
                   [lst('堆疊（索引）', stack), lst('最大面積', [best])])
        stack.append(i)
        if i < len(heights):
            r.snap(f'推入第 {i} 根（高 {x}）。堆疊裡的高度由底到頂遞增。', shown, {k: 'done' for k in stack}, {'i': i},
                   [lst('堆疊（索引）', stack), lst('最大面積', [best])])
    r.result = {'best': best}
    r.snap(f'最後放一根高度 0 的哨兵，把所有柱子都彈出結算。最大矩形面積是 {best}' + (f'（索引 {best_span[0]}~{best_span[1]}）。' if best else '。'), shown,
           {k: 'hit' for k in range(best_span[0], best_span[1] + 1)}, {}, [lst('最大面積', [best])])
    return r
