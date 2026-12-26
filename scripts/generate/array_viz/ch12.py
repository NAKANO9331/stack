"""第 12 章：數論（埃氏篩、輾轉相除）。"""
from .core import Rec, lst, scenario


@scenario
def sieve(n=30):
    cols = 10
    rows = (n + cols - 1) // cols
    r = Rec('sieve', '埃拉托斯特尼篩法：劃掉每個質數的倍數', '綠色是質數，虛線是被劃掉的合數；只需要篩到 √n',
            rows=[f'{i * cols + 1}~' for i in range(rows)], cols=[str(c) for c in range(1, cols + 1)])

    def pos(v):
        return ((v - 1) // cols, (v - 1) % cols)
    grid = [[str(i * cols + c + 1) if i * cols + c + 1 <= n else '' for c in range(cols)] for i in range(rows)]
    is_prime = [True] * (n + 1)
    is_prime[0] = is_prime[1] = False
    status = {pos(1): 'rej'}
    r.snap('1 不是質數。從 2 開始：還沒被劃掉的最小數一定是質數。', grid, dict(status))
    p = 2
    while p * p <= n:
        if is_prime[p]:
            status[pos(p)] = 'hit'
            crossed = []
            for m in range(p * p, n + 1, p):
                if is_prime[m]:
                    crossed.append(m)
                is_prime[m] = False
                status[pos(m)] = 'rej'
            r.snap(f'{p} 是質數。從 {p}² = {p * p} 開始劃掉 {p} 的倍數（更小的倍數已經被更小的質數劃掉了）：新劃掉 {crossed}。',
                   grid, status | {pos(p): 'cur'}, {}, [lst('目前找到的質數', [v for v in range(2, p + 1) if is_prime[v]])])
        p += 1
    primes = [v for v in range(2, n + 1) if is_prime[v]]
    for v in primes:
        status[pos(v)] = 'hit'
    r.result = {'primes': primes}
    r.snap(f'{p}² > {n}，剩下沒被劃掉的都是質數：共 {len(primes)} 個。', grid, status, {}, [lst('質數', primes)])
    return r


@scenario
def euclid(a=252, b=105):
    r = Rec('euclid', '輾轉相除法：gcd(a, b) = gcd(b, a mod b)', '每一步把大的換成餘數，數字至少每兩步減半',
            rows=None, cols=['a', 'b', 'a mod b'])
    steps = []
    x, y = a, b
    while y:
        steps.append((x, y, x % y))
        x, y = y, x % y
    table = []
    for i, (p, q, m) in enumerate(steps):
        table.append([str(p), str(q), str(m)])
        r.snap(f'gcd({p}, {q})：{p} = {p // q} × {q} + {m}，所以 gcd({p}, {q}) = gcd({q}, {m})。', [list(row) for row in table],
               {(i, 2): 'cur'})
    r.result = {'gcd': x}
    table.append([str(x), '0', ''])
    r.snap(f'b 變成 0，gcd({a}, {b}) = {x}。', table, {(len(table) - 1, 0): 'hit'})
    return r
