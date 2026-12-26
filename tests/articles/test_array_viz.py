"""
陣列／表格演示資料的驗證（python3 tests/articles/test_array_viz.py）。

演示資料是 scripts/generate/gen_array_viz.py 真的執行演算法後存下來的快照；這裡：
1. 檢查每張快照的格式（格子、狀態、指標、面板）。
2. 每個演示的產生函式都接受參數，用隨機輸入呼叫，和暴力解比對最後的結果。
"""
import itertools
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts', 'generate'))
import gen_array_viz  # noqa: E402,F401
from array_viz import core  # noqa: E402

FNS = {f.__name__: f for f in core.SCENARIOS}
DATA = {f().id: f().dump() for f in core.SCENARIOS}
RNG = random.Random(3030)
CLASSES = {'cur', 'win', 'done', 'rej', 'hit', 'g0', 'g1', 'g2', 'g3', 'g4', 'g5'}


class Schema(unittest.TestCase):
    def test_every_step_is_well_formed(self):
        for id, d in DATA.items():
            self.assertGreaterEqual(len(d['steps']), 3, id)
            for i, s in enumerate(d['steps']):
                at = f'{id} 第 {i} 步'
                self.assertTrue(s['t'].strip(), at)
                rows = s['cells']
                self.assertTrue(rows and all(isinstance(x, str) for row in rows for x in row), at)
                if d['colLabels']:
                    self.assertTrue(all(len(row) == len(d['colLabels']) for row in rows), at)
                if d['rowLabels']:
                    self.assertEqual(len(rows), len(d['rowLabels']), at)
                for k, v in s['c'].items():
                    r, c = map(int, k.split(','))
                    self.assertTrue(0 <= r < len(rows) and 0 <= c < len(rows[r]), at)
                    self.assertIn(v, CLASSES, at)
                for p in s['ptr']:
                    self.assertTrue(0 <= p['r'] < len(rows) and 0 <= p['c'] < len(rows[p['r']]), at)
                for p in s['p']:
                    self.assertIn('items', p, at)

    def test_ids_unique(self):
        ids = [f().id for f in core.SCENARIOS]
        self.assertEqual(len(ids), len(set(ids)))


def rand_list(lo=-5, hi=9, nmin=1, nmax=9):
    return [RNG.randint(lo, hi) for _ in range(RNG.randint(nmin, nmax))]


class Ch03(unittest.TestCase):
    def test_window_fixed(self):
        for _ in range(300):
            a = rand_list()
            k = RNG.randint(1, len(a))
            self.assertEqual(FNS['window_fixed'](a, k).result['best'], max(sum(a[i:i + k]) for i in range(len(a) - k + 1)))

    def test_window_longest(self):
        for _ in range(300):
            s = ''.join(RNG.choice('abcd') for _ in range(RNG.randint(1, 10)))
            want = max(j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1) if len(set(s[i:j])) == j - i)
            self.assertEqual(FNS['window_longest'](s).result['best'], want, s)

    def test_window_shortest(self):
        for _ in range(300):
            a = rand_list(1, 6)
            t = RNG.randint(1, 20)
            lens = [j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if sum(a[i:j]) >= t]
            self.assertEqual(FNS['window_shortest'](a, t).result['best'], min(lens, default=0), (a, t))

    def test_window_max_deque(self):
        for _ in range(300):
            a = rand_list()
            k = RNG.randint(1, len(a))
            self.assertEqual(FNS['window_max_deque'](a, k).result['out'], [max(a[i:i + k]) for i in range(len(a) - k + 1)], (a, k))

    def test_two_sum_sorted(self):
        for _ in range(300):
            a = sorted(rand_list(0, 15, 2, 9))
            t = RNG.randint(0, 30)
            res = FNS['two_sum_sorted'](a, t).result['pair']
            exists = any(a[i] + a[j] == t for i, j in itertools.combinations(range(len(a)), 2))
            self.assertEqual(res is not None, exists, (a, t))
            if res:
                i, j = res
                self.assertTrue(i < j and a[i] + a[j] == t)

    def test_remove_duplicates(self):
        for _ in range(300):
            a = sorted(rand_list(0, 4))
            res = FNS['remove_duplicates'](a).result
            want = sorted(set(a))
            self.assertEqual((res['k'], res['prefix']), (len(want), want), a)


class Ch04(unittest.TestCase):
    def test_lower_bound(self):
        import bisect
        for _ in range(300):
            a = sorted(rand_list(0, 9))
            t = RNG.randint(-1, 10)
            self.assertEqual(FNS['binary_lower_bound'](a, t).result['index'], bisect.bisect_left(a, t), (a, t))

    def test_binary_answer(self):
        for _ in range(300):
            piles = rand_list(1, 15, 1, 6)
            h = RNG.randint(len(piles), 30)
            want = next(k for k in range(1, max(piles) + 1) if sum(-(-p // k) for p in piles) <= h)
            self.assertEqual(FNS['binary_answer'](piles, h).result['speed'], want, (piles, h))

    def test_quickselect(self):
        for _ in range(300):
            a = rand_list(-9, 9)
            k = RNG.randint(1, len(a))
            self.assertEqual(FNS['quickselect_partition'](a, k).result['value'], sorted(a)[k - 1], (a, k))


class Ch06(unittest.TestCase):
    def test_next_greater(self):
        for _ in range(300):
            t = rand_list(60, 80, 1, 10)
            want = [next((j - i for j in range(i + 1, len(t)) if t[j] > t[i]), 0) for i in range(len(t))]
            self.assertEqual(FNS['monostack_next_greater'](t).result['answer'], want, t)

    def test_largest_rectangle(self):
        for _ in range(300):
            h = rand_list(0, 6, 1, 9)
            want = max(min(h[i:j]) * (j - i) for i in range(len(h)) for j in range(i + 1, len(h) + 1))
            self.assertEqual(FNS['largest_rectangle'](h).result['best'], want, h)


class Ch10(unittest.TestCase):
    def test_house_robber(self):
        for _ in range(300):
            a = rand_list(0, 9)
            want = max(sum(a[i] for i in s) for k in range(len(a) + 1) for s in itertools.combinations(range(len(a)), k)
                       if all(y - x > 1 for x, y in zip(s, s[1:])))
            self.assertEqual(FNS['dp_house_robber'](a).result['best'], want, a)

    def test_knapsack(self):
        for _ in range(300):
            n = RNG.randint(1, 5)
            w = [RNG.randint(1, 5) for _ in range(n)]
            v = [RNG.randint(1, 20) for _ in range(n)]
            cap = RNG.randint(0, 10)
            best = max(sum(v[i] for i in s) for k in range(n + 1) for s in itertools.combinations(range(n), k) if sum(w[i] for i in s) <= cap)
            res = FNS['dp_knapsack'](w, v, cap).result
            self.assertEqual(res['best'], best)
            self.assertLessEqual(sum(w[i] for i in res['chosen']), cap)
            self.assertEqual(sum(v[i] for i in res['chosen']), best)

    def test_lcs(self):
        for _ in range(300):
            a = ''.join(RNG.choice('AB') for _ in range(RNG.randint(1, 7)))
            b = ''.join(RNG.choice('AB') for _ in range(RNG.randint(1, 7)))
            subs = lambda s: {''.join(c) for k in range(len(s) + 1) for c in itertools.combinations(s, k)}  # noqa: E731
            common = subs(a) & subs(b)
            res = FNS['dp_lcs'](a, b).result
            self.assertEqual(res['length'], max(len(x) for x in common))
            self.assertIn(res['lcs'], common)
            self.assertEqual(len(res['lcs']), res['length'])

    def test_coin_change(self):
        for _ in range(300):
            coins = sorted(set(RNG.randint(1, 7) for _ in range(RNG.randint(1, 3))))
            amount = RNG.randint(0, 15)
            best = -1
            for k in range(0, 16):
                if any(sum(c) == amount for c in itertools.combinations_with_replacement(coins, k)):
                    best = k
                    break
            self.assertEqual(FNS['dp_coin_change'](coins, amount).result['best'], best, (coins, amount))

    def test_min_path(self):
        for _ in range(300):
            R, C = RNG.randint(1, 4), RNG.randint(1, 4)
            g = [[RNG.randint(0, 9) for _ in range(C)] for _ in range(R)]
            best = min(sum(g[i][j] for i, j in path) for path in self.paths(R, C))
            self.assertEqual(FNS['dp_min_path'](g).result['best'], best, g)

    def paths(self, R, C):
        for moves in set(itertools.permutations('D' * (R - 1) + 'R' * (C - 1))):
            i = j = 0
            p = [(0, 0)]
            for m in moves:
                i, j = (i + 1, j) if m == 'D' else (i, j + 1)
                p.append((i, j))
            yield p

    def test_stock_cooldown(self):
        def brute(p, i=0, holding=False, cool=False):
            if i == len(p):
                return 0
            best = brute(p, i + 1, holding, False)
            if holding:
                best = max(best, p[i] + brute(p, i + 1, False, True))
            elif not cool:
                best = max(best, -p[i] + brute(p, i + 1, True, False))
            return best
        for _ in range(300):
            p = rand_list(0, 9, 1, 8)
            self.assertEqual(FNS['dp_stock_cooldown'](p).result['best'], brute(p), p)


class Ch11(unittest.TestCase):
    def test_prefix_and_diff(self):
        for _ in range(300):
            a = rand_list()
            qs = [tuple(sorted((RNG.randrange(len(a)), RNG.randrange(len(a))))) for _ in range(3)]
            res = FNS['prefix_sum'](a, qs).result
            self.assertEqual(res['answers'], [sum(a[l:r + 1]) for l, r in qs])
            n = RNG.randint(1, 9)
            ups = [tuple(sorted((RNG.randrange(n), RNG.randrange(n)))) + (RNG.randint(-3, 3),) for _ in range(RNG.randint(1, 4))]
            want = [0] * n
            for l, r, v in ups:
                for i in range(l, r + 1):
                    want[i] += v
            self.assertEqual(FNS['diff_array'](n, ups).result['result'], want)

    def test_heap(self):
        for _ in range(300):
            xs = rand_list(-9, 9, 1, 9)
            k = RNG.randint(0, len(xs))
            res = FNS['heap_ops'](xs, k).result
            self.assertEqual(res['popped'], sorted(xs)[:k])
            h = res['heap']
            self.assertTrue(all(h[(i - 1) // 2] <= h[i] for i in range(1, len(h))))
            self.assertEqual(sorted(h), sorted(xs)[k:])

    def test_fenwick(self):
        for _ in range(300):
            a = rand_list(-9, 9, 1, 12)
            q = RNG.randint(1, len(a))
            self.assertEqual(FNS['fenwick'](a, q).result['sum'], sum(a[:q]))


class Ch02(unittest.TestCase):
    def test_sorts(self):
        for _ in range(300):
            a = rand_list(-9, 9, 1, 10)
            self.assertEqual(FNS['insertion_sort'](a).result['sorted'], sorted(a))
            self.assertEqual(FNS['merge_sort'](a).result['sorted'], sorted(a))


class Ch01(unittest.TestCase):
    def test_dynamic_array(self):
        for n in range(1, 30):
            res = FNS['dynamic_array'](list(range(n))).result
            cap = 1
            while cap < n:
                cap *= 2
            self.assertEqual(res['capacity'], cap)
            self.assertEqual(res['copies'], cap - 1 if n > 1 else 0)
            self.assertLess(res['copies'], 2 * n)

    def test_hash_chaining(self):
        for _ in range(200):
            keys = RNG.sample(range(100), RNG.randint(1, 8))
            b = RNG.randint(3, 9)
            res = FNS['hash_chaining'](keys, b).result
            for i, row in enumerate(res['table']):
                self.assertTrue(all(k % b == i for k in row))


class Ch09(unittest.TestCase):
    def test_bits(self):
        for _ in range(300):
            a, b = RNG.randint(0, 255), RNG.randint(0, 255)
            res = FNS['bit_ops'](a, b, 8).result
            self.assertEqual(res, {'a & b': a & b, 'a | b': a | b, 'a ^ b': a ^ b})
            x = RNG.randint(0, 2**10 - 1)
            self.assertEqual(FNS['kernighan'](x, 10).result['count'], bin(x).count('1'))


class Ch12(unittest.TestCase):
    def test_sieve_and_gcd(self):
        import math
        for n in range(2, 80):
            want = [v for v in range(2, n + 1) if all(v % d for d in range(2, v))]
            self.assertEqual(FNS['sieve'](n).result['primes'], want)
        for _ in range(300):
            a, b = RNG.randint(1, 1000), RNG.randint(1, 1000)
            self.assertEqual(FNS['euclid'](a, b).result['gcd'], math.gcd(a, b))


class Ch13(unittest.TestCase):
    def test_greedy(self):
        import heapq
        from itertools import combinations
        for _ in range(150):
            iv = []
            for _ in range(RNG.randint(1, 8)):
                a = RNG.randint(0, 15)
                iv.append((a, a + RNG.randint(1, 6)))
            best = 0
            for k in range(len(iv), 0, -1):
                if any(all(x[1] <= y[0] or y[1] <= x[0] for x, y in combinations(c, 2)) for c in combinations(iv, k)):
                    best = k
                    break
            chosen = FNS['interval_schedule'](iv).result['chosen']
            self.assertEqual(len(chosen), best)
            self.assertTrue(all(x[1] <= y[0] for x, y in zip(chosen, chosen[1:])))
        for _ in range(200):
            n = RNG.randint(1, 10)
            nums = [RNG.randint(1, 4) for _ in range(n)]
            dist = [0] + [99] * (n - 1)
            for i in range(n):
                for j in range(i + 1, min(n, i + nums[i] + 1)):
                    dist[j] = min(dist[j], dist[i] + 1)
            self.assertEqual(FNS['jump_game'](nums).result['jumps'], dist[-1])
            rt = [RNG.randint(0, 4) for _ in range(n)]
            c = FNS['candy'](rt).result['candies']
            for i in range(n - 1):
                if rt[i] > rt[i + 1]:
                    self.assertGreater(c[i], c[i + 1])
                if rt[i + 1] > rt[i]:
                    self.assertGreater(c[i + 1], c[i])
            self.assertTrue(all(x >= 1 for x in c))
        for _ in range(150):
            R, C = RNG.randint(2, 6), RNG.randint(2, 6)
            g = [''.join('#' if RNG.random() < 0.25 else '.' for _ in range(C)) for _ in range(R)]
            g[0] = '.' + g[0][1:]
            g[-1] = g[-1][:-1] + '.'
            start, goal = (0, 0), (R - 1, C - 1)
            dist = {start: 0}
            q = [start]
            for p in q:
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nq = (p[0] + d[0], p[1] + d[1])
                    if 0 <= nq[0] < R and 0 <= nq[1] < C and g[nq[0]][nq[1]] == '.' and nq not in dist:
                        dist[nq] = dist[p] + 1
                        q.append(nq)
            if goal not in dist:
                continue
            res = FNS['astar_grid'](tuple(g), start, goal).result
            self.assertEqual(res['dist'], dist[goal])
            self.assertEqual(len(res['path']), dist[goal] + 1)


class Ch14(unittest.TestCase):
    def test_strings(self):
        import re
        for _ in range(200):
            p = ''.join(RNG.choice('ab') for _ in range(RNG.randint(1, 12)))
            want = [max([k for k in range(1, i + 1) if p[:k] == p[i - k + 1:i + 1]], default=0) for i in range(len(p))]
            self.assertEqual(FNS['kmp_prefix'](p).result['pi'], want)
            z = FNS['z_function'](p).result['z']
            for i in range(1, len(p)):
                k = 0
                while i + k < len(p) and p[k] == p[i + k]:
                    k += 1
                self.assertEqual(z[i], k)
            s = ''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 10)))
            best = max(len(s[i:j]) for i in range(len(s)) for j in range(i + 1, len(s) + 1) if s[i:j] == s[i:j][::-1])
            self.assertEqual(len(FNS['manacher'](s).result['longest']), best)
            lp = FNS['manacher'](s).result['longest']
            self.assertTrue(lp == lp[::-1] and lp in s)
            a = ''.join(RNG.choice('abc') for _ in range(RNG.randint(0, 6)))
            b = ''.join(RNG.choice('abc') for _ in range(RNG.randint(0, 6)))
            if a and b:
                from functools import lru_cache

                @lru_cache(None)
                def ed(i, j):
                    if i == len(a) or j == len(b):
                        return len(a) - i + len(b) - j
                    if a[i] == b[j]:
                        return ed(i + 1, j + 1)
                    return 1 + min(ed(i + 1, j + 1), ed(i + 1, j), ed(i, j + 1))
                self.assertEqual(FNS['edit_distance'](a, b).result['dist'], ed(0, 0))
            t = ''.join(RNG.choice('ab') for _ in range(RNG.randint(4, 14)))
            m = RNG.randint(1, 4)
            hits = FNS['rolling_hash'](t, m, 31, 7).result['hits']
            for x, y in hits:
                self.assertEqual(t[x:x + m], t[y:y + m])
            res = FNS['suffix_array'](s).result
            self.assertEqual(res['sa'], sorted(range(len(s)), key=lambda i: s[i:]))
            longest = max((len(s[i:j]) for i in range(len(s)) for j in range(i + 1, len(s) + 1) if s.find(s[i:j], i + 1) >= 0), default=0)
            self.assertEqual(len(res['longest_repeat']), longest)
            pats = list({''.join(RNG.choice('ab') for _ in range(RNG.randint(1, 3))) for _ in range(RNG.randint(1, 4))})
            text = ''.join(RNG.choice('ab') for _ in range(RNG.randint(1, 12)))
            want = sorted((m.start(), p) for p in pats for m in re.finditer(f'(?={p})', text))
            self.assertEqual(FNS['ac_automaton'](tuple(pats), text).result['found'], want)


class Ch15(unittest.TestCase):
    def test_subsets(self):
        for n in range(0, 6):
            nums = tuple(range(10, 10 + n))
            res = FNS['subsets_cascade'](nums).result['subsets']
            self.assertEqual(len(res), 1 << n)
            self.assertEqual({tuple(sorted(x)) for x in res}, {tuple(x for i, x in enumerate(nums) if m >> i & 1) for m in range(1 << n)})
            if n:
                codes = FNS['gray_code'](n).result['codes']
                self.assertEqual(sorted(codes), list(range(1 << n)))
                self.assertTrue(all(bin(a ^ b).count('1') == 1 for a, b in zip(codes, codes[1:])))


if __name__ == '__main__':
    unittest.main(verbosity=1)
