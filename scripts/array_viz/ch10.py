"""第 10 章：動態規劃（表格怎麼一格一格填）。"""
from .core import Rec, idx, lst, scenario


@scenario
def dp_house_robber(nums=(2, 7, 9, 3, 1, 4)):
    r = Rec('dp-house-robber', '一維 DP：打家劫舍', 'dp[i] = 只考慮前 i 間房子能偷到的最多錢；每格只看前兩格',
            rows=['nums', 'dp'], cols=[''] + [str(i) for i in range(len(nums))])
    n = len(nums)
    top = [''] + [str(x) for x in nums]
    dp = [0] * (n + 1)
    shown = ['0'] + ['·'] * n
    r.snap('dp[0] = 0：一間都不考慮時是 0。表格多一格，讓「前一間」「前兩間」不用特別處理。', [top, shown], {(1, 0): 'done'})
    for i in range(1, n + 1):
        skip = dp[i - 1]
        take = (dp[i - 2] if i >= 2 else 0) + nums[i - 1]
        dp[i] = max(skip, take)
        shown[i] = str(dp[i])
        deps = {(1, i - 1): 'win', (0, i): 'win'} | ({(1, i - 2): 'win'} if i >= 2 else {})
        choice = '偷' if take > skip else '不偷'
        r.snap(f'第 {i - 1} 間（{nums[i - 1]} 元）：不偷 = dp[{i - 1}] = {skip}；偷 = dp[{i - 2 if i >= 2 else 0}] + {nums[i - 1]} = {take}。'
               f'取較大的 {dp[i]}（{choice}）。', [top, shown], deps | {(1, i): 'cur'})
    r.result = {'best': dp[n]}
    r.snap(f'答案是 dp[{n}] = {dp[n]}。', [top, shown], {(1, n): 'hit'})
    return r


@scenario
def dp_knapsack(weights=(1, 3, 4, 2), values=(15, 20, 30, 18), cap=6):
    n = len(weights)
    r = Rec('dp-knapsack', '0-1 背包：物品一個一個考慮', 'dp[i][c] = 前 i 個物品、容量 c 時的最大價值；每格只看上一列',
            rows=['無'] + [f'#{i}（重{weights[i]}，值{values[i]}）' for i in range(n)], cols=[str(c) for c in range(cap + 1)])
    dp = [[0] * (cap + 1) for _ in range(n + 1)]
    shown = [['0'] * (cap + 1)] + [['·'] * (cap + 1) for _ in range(n)]
    r.snap('第 0 列：一個物品都沒有時，價值都是 0。', shown, {(0, c): 'done' for c in range(cap + 1)})
    for i in range(1, n + 1):
        w, v = weights[i - 1], values[i - 1]
        for c in range(cap + 1):
            dp[i][c] = dp[i - 1][c]
            if c >= w:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - w] + v)
            shown[i][c] = str(dp[i][c])
        deps = {(i - 1, c): 'win' for c in range(cap + 1)}
        r.snap(f'考慮物品 #{i - 1}（重 {w}、值 {v}）：每個容量 c 都是 max(不拿 = 上一列同一格, 拿 = 上一列 c − {w} 那格 + {v})。',
               shown, deps | {(i, c): 'cur' for c in range(cap + 1)})
    # 回溯找出選了哪些
    chosen, c = [], cap
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(i - 1)
            c -= weights[i - 1]
    path, c = {}, cap
    for i in range(n, 0, -1):
        path[(i, c)] = 'hit'
        if dp[i][c] != dp[i - 1][c]:
            c -= weights[i - 1]
    r.result = {'best': dp[n][cap], 'chosen': sorted(chosen)}
    r.snap(f'最大價值是 dp[{n}][{cap}] = {dp[n][cap]}。從右下角往回看哪一列的值有變化，就知道拿了物品 {sorted(chosen)}。',
           shown, path)
    return r


@scenario
def dp_lcs(a='ABCBDAB', b='BDCABA'):
    r = Rec('dp-lcs', '序列 DP：最長公共子序列', 'dp[i][j] = a 的前 i 個字和 b 的前 j 個字的 LCS 長度',
            rows=['∅'] + list(a), cols=['∅'] + list(b))
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    shown = [['0'] * (m + 1)] + [['0'] + ['·'] * m for _ in range(n)]
    r.snap('第 0 列、第 0 欄是空字串，LCS 長度都是 0。', shown, {(0, j): 'done' for j in range(m + 1)} | {(i, 0): 'done' for i in range(n + 1)})
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
            shown[i][j] = str(dp[i][j])
        r.snap(f'填第 {i} 列（字元 {a[i - 1]}）：字元相同時 = 左上 + 1（綠色）；不同時 = max(上, 左)。', shown,
               {(i, j): ('hit' if a[i - 1] == b[j - 1] else 'cur') for j in range(1, m + 1)})
    # 回溯一個 LCS
    i, j, out, path = n, m, [], {}
    while i and j:
        path[(i, j)] = 'win'
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            path[(i, j)] = 'hit'
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    lcs = ''.join(reversed(out))
    r.result = {'length': dp[n][m], 'lcs': lcs}
    r.snap(f'LCS 長度是 {dp[n][m]}。從右下角往回走：字元相同就往左上（取這個字），否則往較大的那邊，得到一個 LCS「{lcs}」。', shown, path)
    return r


@scenario
def dp_coin_change(coins=(1, 3, 4), amount=6):
    r = Rec('dp-coin-change', '完全背包：湊出金額的最少硬幣數', 'dp[x] = 湊出 x 元最少要幾枚；每種硬幣都可以用無限次',
            rows=['dp'], cols=[str(x) for x in range(amount + 1)])
    INF = float('inf')
    dp = [0] + [INF] * amount

    def show():
        return ['∞' if v == INF else str(v) for v in dp]
    r.snap('dp[0] = 0，其他先設為 ∞（還湊不出來）。', show(), {0: 'done'})
    for x in range(1, amount + 1):
        best_coin = None
        for c in coins:
            if c <= x and dp[x - c] + 1 < dp[x]:
                dp[x] = dp[x - c] + 1
                best_coin = c
        deps = {x - c: 'win' for c in coins if c <= x}
        txt = (f'dp[{x}] = min(dp[{x} − 硬幣] + 1)：' + '、'.join(f'用 {c} → dp[{x - c}] + 1 = {"∞" if dp[x - c] == INF else dp[x - c] + 1}'
                                                           for c in coins if c <= x) + f'，取 {"∞" if dp[x] == INF else dp[x]}。')
        r.snap(txt, show(), deps | {x: 'cur'})
    r.result = {'best': -1 if dp[amount] == INF else dp[amount]}
    r.snap(f'答案 dp[{amount}] = {r.result["best"]}。注意貪心（先拿最大的 4）會得到 4+1+1 = 3 枚，DP 找到 3+3 = 2 枚。'
           if r.result['best'] == 2 and amount == 6 and tuple(coins) == (1, 3, 4) else f'答案 dp[{amount}] = {r.result["best"]}。',
           show(), {amount: 'hit'})
    return r


@scenario
def dp_min_path(grid=((1, 3, 1, 2), (1, 5, 1, 3), (4, 2, 1, 1))):
    rows, cols = len(grid), len(grid[0])
    r = Rec('dp-min-path', '網格 DP：最小路徑和', 'dp[r][c] = 從左上走到 (r, c) 的最小路徑和；只能往右或往下',
            rows=[str(i) for i in range(rows)], cols=[str(j) for j in range(cols)])
    dp = [[0] * cols for _ in range(rows)]
    shown = [[f'{grid[i][j]}' for j in range(cols)] for i in range(rows)]
    r.snap('一開始格子裡是每格的成本。接下來把它們換成 dp 值，由上到下、由左到右填。', shown, {})
    for i in range(rows):
        for j in range(cols):
            if i == 0 and j == 0:
                dp[i][j] = grid[0][0]
                src = '起點'
            elif i == 0:
                dp[i][j] = dp[i][j - 1] + grid[i][j]
                src = '只能從左邊來'
            elif j == 0:
                dp[i][j] = dp[i - 1][j] + grid[i][j]
                src = '只能從上面來'
            else:
                dp[i][j] = min(dp[i - 1][j], dp[i][j - 1]) + grid[i][j]
                src = f'min(上 {dp[i - 1][j]}, 左 {dp[i][j - 1]}) + {grid[i][j]}'
            shown[i][j] = str(dp[i][j])
            deps = ({(i - 1, j): 'win'} if i else {}) | ({(i, j - 1): 'win'} if j else {})
            if j == cols - 1:
                r.snap(f'第 {i} 列填完（最後一格：{src} = {dp[i][j]}）。', shown,
                       {(i, k): 'done' for k in range(cols)} | deps | {(i, j): 'cur'})
    path, i, j = {}, rows - 1, cols - 1
    while True:
        path[(i, j)] = 'hit'
        if i == 0 and j == 0:
            break
        if i == 0 or (j > 0 and dp[i][j - 1] <= dp[i - 1][j]):
            j -= 1
        else:
            i -= 1
    r.result = {'best': dp[-1][-1]}
    r.snap(f'最小路徑和是右下角的 {dp[-1][-1]}。往回走「較小的那個來源」就能還原路徑（綠色）。', shown, path)
    return r


@scenario
def dp_stock_cooldown(prices=(1, 2, 3, 0, 2)):
    n = len(prices)
    r = Rec('dp-stock-cooldown', '狀態機 DP：買賣股票（含冷卻期）', '每天有三種狀態：持有、剛賣出（明天冷卻）、空手可買',
            rows=['價格', '持有', '剛賣出', '空手'], cols=[f'第{i}天' for i in range(n)])
    NEG = float('-inf')
    hold, sold, rest = -prices[0], NEG, 0
    shown = [[str(p) for p in prices], ['·'] * n, ['·'] * n, ['·'] * n]

    def fmt(v):
        return '−∞' if v == NEG else str(v)
    shown[1][0], shown[2][0], shown[3][0] = fmt(hold), fmt(sold), fmt(rest)
    r.snap(f'第 0 天：買入 → 持有 = −{prices[0]}；不可能已經賣出（−∞）；空手 = 0。', shown, {(k, 0): 'cur' for k in (1, 2, 3)})
    for i in range(1, n):
        p = prices[i]
        new_hold = max(hold, rest - p)
        new_sold = hold + p
        new_rest = max(rest, sold)
        hold, sold, rest = new_hold, new_sold, new_rest
        shown[1][i], shown[2][i], shown[3][i] = fmt(hold), fmt(sold), fmt(rest)
        r.snap(f'第 {i} 天（{p}）：持有 = max(昨天持有, 昨天空手 − {p}) = {fmt(hold)}；剛賣出 = 昨天持有 + {p} = {fmt(sold)}；'
               f'空手 = max(昨天空手, 昨天剛賣出) = {fmt(rest)}。', shown,
               {(k, i - 1): 'win' for k in (1, 2, 3)} | {(k, i): 'cur' for k in (1, 2, 3)})
    best = max(sold, rest)
    r.result = {'best': best}
    r.snap(f'最後不能還持有股票，答案是 max(剛賣出, 空手) = {best}。', shown,
           {(2, n - 1): 'hit' if sold >= rest else '', (3, n - 1): 'hit' if rest >= sold else ''})
    return r
