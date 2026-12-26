"""第 14 章：字串（KMP 前綴函數、Z 函數、Manacher、編輯距離、滾動雜湊、後綴陣列、AC 自動機）。"""
from collections import deque

from .core import Rec, idx, lst, scenario


@scenario
def kmp_prefix(p='ababcabab'):
    n = len(p)
    r = Rec('kmp-prefix', 'KMP 前綴函數：pi[i] = 最長的「相同前綴與後綴」', '不從頭比對，而是沿著 pi 往回跳到下一個可能的長度',
            rows=['字元', 'pi'], cols=idx(n))
    pi = [0] * n
    shown = ['0'] + [''] * (n - 1)
    r.snap(f'pi[0] = 0：長度 1 的字串沒有「真」前綴後綴。', [list(p), shown], {(1, 0): 'done'})
    for i in range(1, n):
        k = pi[i - 1]
        jumps = []
        while k and p[i] != p[k]:
            jumps.append(k)
            k = pi[k - 1]
        if p[i] == p[k]:
            k += 1
        pi[i] = k
        shown[i] = str(k)
        why = f'先試延長 pi[{i - 1}] = {pi[i - 1]}：比較 p[{i}] 和 p[{pi[i - 1]}]' + (f'，不同，沿 pi 往回跳過長度 {jumps}' if jumps else '') + '。'
        c = {(0, j): 'win' for j in range(k)} | {(0, j): 'g1' for j in range(i - k + 1, i + 1)} if k else {}
        c[(1, i)] = 'cur'
        r.snap(f'{why} pi[{i}] = {k}' + (f'：「{p[:k]}」既是前綴也是以 {i} 結尾的後綴。' if k else '：沒有相同的前綴後綴。'),
               [list(p), shown], c)
    r.result = {'pi': pi}
    r.snap(f'完成。每次 k 最多 +1，往回跳只會讓 k 變小，所以總共 O(n)。', [list(p), shown], {(1, j): 'hit' for j in range(n)})
    return r


@scenario
def z_function(s='aabcaabxaaz'):
    n = len(s)
    r = Rec('z-function', 'Z 函數：z[i] = 從 i 開始和整個字串的最長共同前綴', '[l, r) 是目前右端最遠的匹配段；i 在裡面時可以直接借用 z[i − l]',
            rows=['字元', 'z'], cols=idx(n))
    z = [0] * n
    shown = ['-'] + [''] * (n - 1)
    l = rr = 0
    r.snap('z[0] 沒有定義（整個字串），記為 −。', [list(s), shown], {})
    for i in range(1, n):
        borrowed = 0
        if i < rr:
            borrowed = min(rr - i, z[i - l])
        k = borrowed
        while i + k < n and s[k] == s[i + k]:
            k += 1
        z[i] = k
        shown[i] = str(k)
        note = f'i 在 [{l}, {rr}) 裡，先借用 min(r − i, z[{i - l}]) = {borrowed}，再往後比。' if i < rr else 'i 不在匹配段裡，從頭比。'
        if i + k > rr:
            l, rr = i, i + k
        c = {(0, j): 'win' for j in range(k)} | {(0, j): 'g1' for j in range(i, i + k)}
        c[(1, i)] = 'cur'
        r.snap(f'{note} z[{i}] = {k}。', [list(s), shown], c, {'l': l, 'r': rr if rr < n else None})
    r.result = {'z': z}
    r.snap('r 只會往右移，總共 O(n)。', [list(s), shown], {(1, j): 'hit' for j in range(1, n)})
    return r


@scenario
def manacher(s='abacabacd'):
    t = '#' + '#'.join(s) + '#'
    n = len(t)
    r = Rec('manacher', 'Manacher：利用對稱，O(n) 求每個中心的回文半徑', '字元間插入 #，奇偶長度統一處理；d[i] 是以 i 為中心的回文半徑（不含自己）',
            rows=['字元', 'd'], cols=idx(n))
    d = [0] * n
    shown = [''] * n
    c = rgt = 0
    r.snap(f'把「{s}」變成「{t}」：每個回文都以某個位置為中心、長度是奇數。', [list(t), shown], {})
    for i in range(n):
        mirror = 2 * c - i
        k = min(rgt - i, d[mirror]) if i < rgt else 0
        start = k
        while i - k - 1 >= 0 and i + k + 1 < n and t[i - k - 1] == t[i + k + 1]:
            k += 1
        d[i] = k
        shown[i] = str(k)
        if i + k > rgt:
            c, rgt = i, i + k
        if k >= 2 or start:
            note = f'鏡像位置 {mirror} 的半徑是 {d[mirror]}，先借用 {start}，' if start else ''
            cls = {(0, j): 'win' for j in range(i - k, i + k + 1)}
            cls[(1, i)] = 'cur'
            r.snap(f'中心 {i}：{note}擴展到半徑 {k}，對應原字串的回文「{t[i - k:i + k + 1].replace("#", "")}」。', [list(t), shown], cls,
                   {'C': c, 'R': rgt})
    best = max(range(n), key=lambda i: d[i])
    pal = t[best - d[best]:best + d[best] + 1].replace('#', '')
    r.result = {'d': d, 'longest': pal}
    r.snap(f'最大半徑 {d[best]} 在中心 {best}，最長回文是「{pal}」，長度剛好等於半徑。', [list(t), shown],
           {(0, j): 'hit' for j in range(best - d[best], best + d[best] + 1)})
    return r


@scenario
def edit_distance(a='horse', b='ros'):
    m, n = len(a), len(b)
    r = Rec('edit-distance', '編輯距離：dp[i][j] = a 前 i 個字元變成 b 前 j 個字元的最少操作', '相同字元抄左上；不同時取 左上（替換）、上（刪除）、左（插入）的最小值 + 1',
            rows=['∅'] + list(a), cols=['∅'] + list(b))
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    grid = [['' for _ in range(n + 1)] for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
        grid[i][0] = str(i)
    for j in range(n + 1):
        dp[0][j] = j
        grid[0][j] = str(j)
    r.snap('第一列、第一欄：空字串和長度 k 的字串差 k 次插入或刪除。', [row[:] for row in grid],
           {(i, 0): 'done' for i in range(m + 1)} | {(0, j): 'done' for j in range(n + 1)})
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
                why = f'a[{i - 1}] = b[{j - 1}] = {a[i - 1]}，不用操作，抄左上 {dp[i - 1][j - 1]}'
                src = {(i - 1, j - 1): 'win'}
            else:
                dp[i][j] = 1 + min(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1])
                why = (f'{a[i - 1]} ≠ {b[j - 1]}：1 + min(替換 {dp[i - 1][j - 1]}, 刪除 {dp[i - 1][j]}, 插入 {dp[i][j - 1]}) = {dp[i][j]}')
                src = {(i - 1, j - 1): 'win', (i - 1, j): 'win', (i, j - 1): 'win'}
            grid[i][j] = str(dp[i][j])
        r.snap(f'填完第 {i} 列（a 的前 {i} 個字元「{a[:i]}」）。最後一格：{why}。', [row[:] for row in grid], src | {(i, n): 'cur'})
    path, i, j = [], m, n
    while i or j:
        path.append((i, j))
        if i and j and a[i - 1] == b[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            i, j = i - 1, j - 1
        elif i and j and dp[i][j] == dp[i - 1][j - 1] + 1:
            i, j = i - 1, j - 1
        elif i and dp[i][j] == dp[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    path.append((0, 0))
    r.result = {'dist': dp[m][n]}
    r.snap(f'答案在右下角：{dp[m][n]}。沿著來源往回走，就能還原出操作步驟。', grid, {p: 'hit' for p in path})
    return r


@scenario
def rolling_hash(s='abracadabra', m=4, base=31, mod=101):
    n = len(s)
    r = Rec('rolling-hash', '滾動雜湊：視窗右移時 O(1) 更新雜湊值', f'h = (h − s[i−m]·B^(m−1))·B + s[i]，B = {base}、mod = {mod}（示範用的小模數）',
            rows=['字元', '值', '視窗雜湊'], cols=idx(n))
    val = [ord(c) - 96 for c in s]
    hs = [''] * n
    h = 0
    for i in range(m):
        h = (h * base + val[i]) % mod
    hs[m - 1] = str(h)
    power = pow(base, m - 1, mod)
    r.snap(f'先算第一個視窗「{s[:m]}」的雜湊 = {h}（把字串當成 {base} 進位的數）。先算好 B^{m - 1} mod {mod} = {power}。', [list(s), [str(v) for v in val], hs[:]],
           {j: 'win' for j in range(m)} | {(2, m - 1): 'cur'})
    seen = {h: [0]}
    hits = []
    for i in range(m, n):
        old = h
        h = ((h - val[i - m] * power) * base + val[i]) % mod
        hs[i] = str(h)
        start = i - m + 1
        note, real = '', False
        if h in seen:
            for st in seen[h]:
                if s[st:st + m] == s[start:start + m]:
                    hits.append((st, start))
                    note = f'雜湊和位置 {st} 相同，再逐字確認：「{s[start:start + m]}」真的相同。'
                    real = True
                    break
            else:
                note = f'雜湊和位置 {seen[h]} 相同，但逐字比較不同：這是碰撞。'
        seen.setdefault(h, []).append(start)
        r.snap(f'右移：去掉 {s[i - m]}、加上 {s[i]}：({old} − {val[i - m]}·{power})·{base} + {val[i]} ≡ {h}。{note}',
               [list(s), [str(v) for v in val], hs[:]],
               {(0, j): 'win' for j in range(start, i + 1)} | {(0, i - m): 'rej', (2, i): 'hit' if real else ('rej' if note else 'cur')})
    r.result = {'hits': hits}
    r.snap(f'每個視窗 O(1)，總共 O(n)。雜湊相同時要再確認（或用夠大的模數、雙模數讓碰撞機率極低）。', [list(s), [str(v) for v in val], hs], {})
    return r


@scenario
def suffix_array(s='banana'):
    n = len(s)
    sa = sorted(range(n), key=lambda i: s[i:])
    rank = [0] * n
    for k, i in enumerate(sa):
        rank[i] = k
    lcp = [0] * n
    h = 0
    for i in range(n):
        if rank[i] == 0:
            h = 0
            continue
        j = sa[rank[i] - 1]
        while i + h < n and j + h < n and s[i + h] == s[j + h]:
            h += 1
        lcp[rank[i]] = h
        if h:
            h -= 1
    r = Rec('suffix-array', '後綴陣列：把所有後綴排序', 'sa[k] 是排第 k 小的後綴從哪裡開始；lcp[k] 是它和前一個後綴的最長共同前綴',
            rows=[f'第 {k} 小' for k in range(n)], cols=['sa', 'lcp'] + [str(c) for c in range(n)])

    def row(k, show_lcp):
        i = sa[k]
        suf = list(s[i:]) + [''] * i
        return [str(i), str(lcp[k]) if show_lcp and k else ('-' if show_lcp else '')] + suf
    r.snap(f'「{s}」有 {n} 個後綴，按字典序排序。', [row(k, False) for k in range(n)], {(k, 0): 'cur' for k in range(n)})
    r.snap('相鄰後綴的最長共同前綴（LCP）。相同的子字串一定是某些後綴的前綴，而且在排序後相鄰。', [row(k, True) for k in range(n)],
           {(k, 2 + j): 'win' for k in range(1, n) for j in range(lcp[k])} | {(k, 1): 'cur' for k in range(1, n)})
    best = max(range(n), key=lambda k: lcp[k])
    rep = s[sa[best]:sa[best] + lcp[best]]
    r.result = {'sa': sa, 'lcp': lcp, 'longest_repeat': rep}
    r.snap(f'最長的重複子字串 = 最大的 LCP = {lcp[best]}：「{rep}」。不同子字串的個數 = 所有後綴長度和 − LCP 總和 = '
           f'{n * (n + 1) // 2} − {sum(lcp)} = {n * (n + 1) // 2 - sum(lcp)}。', [row(k, True) for k in range(n)],
           {(best, 2 + j): 'hit' for j in range(lcp[best])} | {(best - 1, 2 + j): 'hit' for j in range(lcp[best])})
    return r


@scenario
def ac_automaton(patterns=('he', 'she', 'his', 'hers'), text='ahishers'):
    children = [{}]
    fail = [0]
    out = [[]]
    names = ['']
    for p in patterns:
        v = 0
        for ch in p:
            if ch not in children[v]:
                children.append({})
                fail.append(0)
                out.append([])
                names.append(names[v] + ch)
                children[v][ch] = len(children) - 1
            v = children[v][ch]
        out[v].append(p)
    q = deque(children[0].values())
    order = list(q)
    while q:
        v = q.popleft()
        for ch, u in children[v].items():
            f = fail[v]
            while f and ch not in children[f]:
                f = fail[f]
            fail[u] = children[f][ch] if ch in children[f] and children[f][ch] != u else 0
            out[u] = out[u] + out[fail[u]]
            q.append(u)
            order.append(u)
    N = len(children)
    r = Rec('ac-automaton', 'AC 自動機：Trie + 失配指標', '每一列是 Trie 的一個節點；fail 指向「目前字串最長的、也在 Trie 裡的真後綴」',
            rows=[f'{v}' for v in range(N)], cols=['字串', 'fail', 'fail 的字串', '輸出'])
    rows = [[names[v] or '(根)', '', '', ''] for v in range(N)]
    r.snap(f'先把模式 {list(patterns)} 插入 Trie，共 {N} 個節點。', [x[:] for x in rows], {})
    for v in order:
        rows[v][1] = str(fail[v])
        rows[v][2] = names[fail[v]] or '(根)'
        rows[v][3] = ','.join(out[v])
    r.snap('BFS 一層一層算 fail：u = v 走 ch，就從 fail[v] 開始找能走 ch 的節點。輸出要合併 fail 鏈上的輸出（she 結尾時也看到 he）。',
           [x[:] for x in rows], {(v, 1): 'win' for v in range(1, N)} | {(v, 3): 'hit' for v in range(N) if out[v]})
    v, found = 0, []
    for i, ch in enumerate(text):
        while v and ch not in children[v]:
            v = fail[v]
        v = children[v].get(ch, 0)
        for p in out[v]:
            found.append((i - len(p) + 1, p))
        r.snap(f'讀 text[{i}] = {ch}：走到節點 {v}「{names[v] or "根"}」' + (f'，找到 {out[v]}。' if out[v] else '。'), [x[:] for x in rows],
               {(v, 0): 'cur'} | ({(v, 3): 'hit'} if out[v] else {}), {}, [lst('已找到 (位置, 模式)', found)])
    r.result = {'found': sorted(found)}
    r.snap(f'整段文字只掃一次，就找出所有模式的所有出現位置：{sorted(found)}。', [x[:] for x in rows], {}, {}, [lst('已找到 (位置, 模式)', sorted(found))])
    return r
