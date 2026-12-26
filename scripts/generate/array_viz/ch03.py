"""第 3 章：滑動視窗與雙指標。"""
from collections import deque

from .core import Rec, idx, lst, scenario


@scenario
def window_fixed(nums=(1, 12, -5, -6, 50, 3), k=4):
    r = Rec('window-fixed', '定長視窗：右邊進一個、左邊出一個', '藍底是目前的視窗；每次只更新進出的兩個數', cols=idx(len(nums)))
    nums = list(nums)
    s = best = None
    for right in range(len(nums)):
        s = (s or 0) + nums[right]
        win = {i: 'win' for i in range(max(0, right - k + 1), right + 1)}
        if right < k - 1:
            r.snap(f'先把 nums[{right}]={nums[right]} 放進視窗，視窗還不滿 {k} 個，總和 {s}。', nums, win, {'right': right}, [lst('視窗總和', [s])])
            continue
        left = right - k + 1
        if best is None or s > best:
            best = s
            msg = f'視窗 [{left}, {right}] 的總和 {s}，是目前最大。'
        else:
            msg = f'視窗 [{left}, {right}] 的總和 {s}，沒有比 {best} 大。'
        r.snap(msg, nums, win, {'left': left, 'right': right}, [lst('視窗總和', [s]), lst('最大總和', [best])])
        s -= nums[left]
        if right + 1 < len(nums):
            r.snap(f'視窗要往右移：先把左端 nums[{left}]={nums[left]} 移出，總和變成 {s}。', nums,
                   {i: 'win' for i in range(left + 1, right + 1)} | {left: 'rej'}, {'left': left + 1, 'right': right},
                   [lst('視窗總和', [s]), lst('最大總和', [best])])
    r.result = {'best': best}
    r.snap(f'所有長度 {k} 的視窗都看過了，最大總和是 {best}。', nums, {}, {}, [lst('最大總和', [best])])
    return r


@scenario
def window_longest(s='abcabcbb'):
    r = Rec('window-longest', '不定長視窗：最長的不重複子字串', '右端一直擴張；出現重複就收縮左端，直到視窗又合法', cols=idx(len(s)))
    chars = list(s)
    last, left, best, best_range = {}, 0, 0, (0, -1)
    for right, ch in enumerate(chars):
        if ch in last and last[ch] >= left:
            old = left
            left = last[ch] + 1
            r.snap(f's[{right}]=\'{ch}\' 在視窗裡出現過（位置 {last[ch]}），左端從 {old} 跳到 {left}，視窗才又沒有重複。', chars,
                   {i: 'win' for i in range(left, right)} | {right: 'cur'} | {i: 'rej' for i in range(old, left)},
                   {'left': left, 'right': right}, [lst('目前最長', [best])])
        last[ch] = right
        if right - left + 1 > best:
            best, best_range = right - left + 1, (left, right)
            msg = f'加入 \'{ch}\'，視窗 [{left}, {right}] 長度 {best}，更新最長。'
        else:
            msg = f'加入 \'{ch}\'，視窗 [{left}, {right}] 長度 {right - left + 1}。'
        r.snap(msg, chars, {i: 'win' for i in range(left, right + 1)}, {'left': left, 'right': right}, [lst('目前最長', [best])])
    r.result = {'best': best}
    r.snap(f'掃描完畢，最長的不重複子字串長度是 {best}（例如位置 {best_range[0]}~{best_range[1]}）。', chars,
           {i: 'hit' for i in range(best_range[0], best_range[1] + 1)}, {}, [lst('答案', [best])])
    return r


@scenario
def window_shortest(nums=(2, 3, 1, 2, 4, 3), target=7):
    r = Rec('window-shortest', '不定長視窗：總和 ≥ target 的最短子陣列', '視窗合法時盡量收縮左端，每縮一次就更新答案', cols=idx(len(nums)))
    nums = list(nums)
    left = s = 0
    best = None
    for right, x in enumerate(nums):
        s += x
        r.snap(f'右端加入 nums[{right}]={x}，總和 {s}。', nums, {i: 'win' for i in range(left, right + 1)},
               {'left': left, 'right': right}, [lst('總和', [s]), lst('最短長度', [best or '—'])])
        while s >= target:
            if best is None or right - left + 1 < best:
                best = right - left + 1
            r.snap(f'總和 {s} ≥ {target}，視窗 [{left}, {right}] 合法，長度 {right - left + 1}；試著把左端 nums[{left}]={nums[left]} 移出。', nums,
                   {i: 'win' for i in range(left, right + 1)} | {left: 'cur'}, {'left': left, 'right': right},
                   [lst('總和', [s]), lst('最短長度', [best])])
            s -= nums[left]
            left += 1
    r.result = {'best': best or 0}
    r.snap(f'結束。最短長度是 {best or 0}。', nums, {}, {}, [lst('最短長度', [best or 0])])
    return r


@scenario
def window_max_deque(nums=(1, 3, -1, -3, 5, 3, 6, 7), k=3):
    r = Rec('window-max-deque', '單調佇列：每個視窗的最大值', '佇列裡存索引，對應的值由大到小；最前面就是視窗最大值', cols=idx(len(nums)))
    nums = list(nums)
    dq, out = deque(), []
    for i, x in enumerate(nums):
        removed = []
        while dq and nums[dq[-1]] <= x:
            removed.append(dq.pop())
        if dq and dq[0] <= i - k:
            dq.popleft()
        dq.append(i)
        win = {j: 'win' for j in range(max(0, i - k + 1), i + 1)}
        win.update({j: 'rej' for j in removed})
        if i >= k - 1:
            win[dq[0]] = 'hit'
        msg = f'nums[{i}]={x} 進來' + (f'，佇列尾端比它小（或相等）的 ' + '、'.join(f'nums[{j}]={nums[j]}' for j in removed) + ' 以後不可能再當最大值，移除' if removed else '') + '。'
        if i >= k - 1:
            out.append(nums[dq[0]])
            msg += f' 視窗 [{i - k + 1}, {i}] 的最大值是佇列最前面的 nums[{dq[0]}]={nums[dq[0]]}。'
        r.snap(msg, nums, win, {'i': i}, [lst('佇列（索引）', list(dq)), lst('對應的值', [nums[j] for j in dq]), lst('答案', out)])
    r.result = {'out': out}
    r.snap(f'完成，每個視窗的最大值：{out}。', nums, {}, {}, [lst('答案', out)])
    return r


@scenario
def two_sum_sorted(nums=(1, 3, 4, 6, 8, 11), target=10):
    r = Rec('two-sum-sorted', '相向雙指標：排序陣列裡找兩數和', '和太小就右移 left，太大就左移 right，每次排除一個數', cols=idx(len(nums)))
    nums = list(nums)
    left, right = 0, len(nums) - 1
    gone = {}
    ans = None
    while left < right:
        s = nums[left] + nums[right]
        if s == target:
            ans = (left, right)
            r.snap(f'nums[{left}] + nums[{right}] = {nums[left]} + {nums[right]} = {s}，找到了。', nums, gone | {left: 'hit', right: 'hit'},
                   {'left': left, 'right': right})
            break
        if s < target:
            r.snap(f'{nums[left]} + {nums[right]} = {s} < {target}：就算配最大的 nums[{right}] 都不夠，nums[{left}] 不可能是答案，left 右移。', nums,
                   gone | {left: 'cur', right: 'win'}, {'left': left, 'right': right})
            gone[left] = 'rej'
            left += 1
        else:
            r.snap(f'{nums[left]} + {nums[right]} = {s} > {target}：配最小的 nums[{left}] 都太大，nums[{right}] 不可能是答案，right 左移。', nums,
                   gone | {left: 'win', right: 'cur'}, {'left': left, 'right': right})
            gone[right] = 'rej'
            right -= 1
    r.result = {'pair': list(ans) if ans else None}
    if ans is None:
        r.snap('兩個指標相遇，沒有答案。', nums, gone, {})
    return r


@scenario
def remove_duplicates(nums=(0, 0, 1, 1, 1, 2, 2, 3, 3, 4)):
    r = Rec('remove-duplicates', '同向雙指標：原地去除重複', 'slow 左邊是整理好的結果；fast 往前找下一個不同的數', cols=idx(len(nums)))
    a = list(nums)
    slow = 1
    r.snap('第一個數一定保留，slow=1 表示「下一個要寫入的位置」。', a, {0: 'done'}, {'slow': 1, 'fast': 1})
    for fast in range(1, len(a)):
        done = {i: 'done' for i in range(slow)}
        if a[fast] != a[slow - 1]:
            a[slow] = a[fast]
            r.snap(f'a[{fast}]={a[fast]} 和最後保留的數不同，寫到 a[{slow}]，slow 前進。', a, done | {slow: 'hit', fast: 'cur'},
                   {'slow': slow, 'fast': fast})
            slow += 1
        else:
            r.snap(f'a[{fast}]={a[fast]} 和最後保留的 {a[slow - 1]} 相同，跳過。', a, done | {fast: 'rej'}, {'slow': slow, 'fast': fast})
    r.result = {'k': slow, 'prefix': a[:slow]}
    r.snap(f'完成：前 {slow} 個數 {a[:slow]} 就是去重後的結果（後面的內容不重要）。', a, {i: 'done' for i in range(slow)}, {'slow': slow})
    return r
