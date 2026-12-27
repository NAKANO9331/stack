"""第 10 章（動態規劃）文章程式碼的驗證：python3 tests/articles/test_ch10_articles.py
參考解大多是「直接列舉所有選法」，和文章的 DP 寫法完全不同。"""
import bisect
import itertools
import math
import os
import sys
import unittest
from functools import lru_cache

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '10'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(1010)
INF = math.inf


def ns(name):
    return _ns(CH, name)


def rl(lo=-5, hi=9, nmin=1, nmax=9):
    return [RNG.randint(lo, hi) for _ in range(RNG.randint(nmin, nmax))]


def subsets(n):
    for k in range(n + 1):
        yield from itertools.combinations(range(n), k)


def subseqs(s):
    return {''.join(c) if isinstance(s, str) else tuple(c) for k in range(len(s) + 1) for c in itertools.combinations(s, k)}


class A00(unittest.TestCase):
    def test_climb(self):
        N = ns('00_introduction')
        for n in range(0, 25):
            want = sum(1 for k in range(n + 1) for ones in [n - 2 * k] if ones >= 0 for _ in [0]
                       for c in [math.comb(ones + k, k)] for __ in range(c))
            for f in ('climb_naive', 'climb_memo', 'climb_table', 'climb'):
                if f == 'climb_naive' and n > 20:
                    continue
                self.assertEqual(N[f](n), want, (f, n))


class A01(unittest.TestCase):
    def nonadjacent_best(self, a):
        return max(sum(a[i] for i in s) for s in subsets(len(a)) if all(y - x > 1 for x, y in zip(s, s[1:])))

    def test_rob(self):
        N = ns('01_one_dimensional_dp')
        for _ in range(300):
            a = rl(0, 9, 1, 9)
            self.assertEqual(N['rob'](a), self.nonadjacent_best(a))
            n = len(a)
            want = max(sum(a[i] for i in s) for s in subsets(n)
                       if all(y - x > 1 for x, y in zip(s, s[1:])) and not (n > 1 and 0 in s and n - 1 in s))
            self.assertEqual(N['rob_circle'](a), want, a)

    def test_decode_and_word_break(self):
        N = ns('01_one_dimensional_dp')
        for _ in range(400):
            s = ''.join(RNG.choice('0122367') for _ in range(RNG.randint(1, 8)))

            @lru_cache(None)
            def ways(i):
                if i == len(s):
                    return 1
                total = 0
                for L in (1, 2):
                    piece = s[i:i + L]
                    if len(piece) == L and piece[0] != '0' and 1 <= int(piece) <= 26:
                        total += ways(i + L)
                return total
            self.assertEqual(N['num_decodings'](s), ways(0), s)
            t = ''.join(RNG.choice('ab') for _ in range(RNG.randint(1, 8)))
            words = list({''.join(RNG.choice('ab') for _ in range(RNG.randint(1, 3))) for _ in range(RNG.randint(1, 4))})

            @lru_cache(None)
            def ok(i):
                return i == len(t) or any(t.startswith(w, i) and ok(i + len(w)) for w in words)
            self.assertEqual(N['word_break'](t, words), ok(0), (t, words))

    def test_subarrays_and_lis(self):
        N = ns('01_one_dimensional_dp')
        for _ in range(400):
            a = rl(-5, 5, 1, 8)
            spans = [(i, j) for i in range(len(a)) for j in range(i + 1, len(a) + 1)]
            self.assertEqual(N['max_sub_array'](a), max(sum(a[i:j]) for i, j in spans))
            self.assertEqual(N['max_product'](a), max(math.prod(a[i:j]) for i, j in spans), a)
            lis = max(len(s) for s in subsets(len(a)) if all(a[x] < a[y] for x, y in zip(s, s[1:])))
            self.assertEqual(N['length_of_lis'](a), lis)

    def test_cpp(self):
        out = run_cpp(CH, '01_one_dimensional_dp', 'int rob', """
int main() {
    mt19937 rng(14);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 10 + 1; vector<int> a(n); for (auto& x : a) x = rng() % 10;
        int best = 0;
        for (int m = 0; m < (1 << n); m++) { if (m & (m >> 1)) continue; int s = 0; for (int i = 0; i < n; i++) if (m >> i & 1) s += a[i]; best = max(best, s); }
        if (rob(a) != best) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A02(unittest.TestCase):
    def test_palindromes(self):
        N = ns('02_interval_dp')
        for _ in range(400):
            s = ''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 9)))
            self.assertEqual(N['longest_palindrome_subseq'](s), max(len(x) for x in subseqs(s) if x == x[::-1]))
            subs = [s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)]
            self.assertEqual(N['count_substrings'](s), sum(x == x[::-1] for x in subs))
            got = N['longest_palindrome'](s)
            self.assertTrue(got == got[::-1] and got in s)
            self.assertEqual(len(got), max(len(x) for x in subs if x == x[::-1]))

    def test_balloons(self):
        f = ns('02_interval_dp')['max_coins']
        for _ in range(200):
            a = rl(0, 9, 1, 6)

            def best(arr):
                if not arr:
                    return 0
                b = [1] + arr + [1]
                return max(b[i] * b[i + 1] * b[i + 2] + best(arr[:i] + arr[i + 1:]) for i in range(len(arr)))
            self.assertEqual(f(a), best(a), a)

    def test_triangulation_and_stick(self):
        N = ns('02_interval_dp')
        for _ in range(200):
            v = rl(1, 9, 3, 7)

            @lru_cache(None)
            def tri(poly):
                if len(poly) < 3:
                    return 0
                # 邊 (poly[0], poly[-1]) 屬於某個三角形，列舉第三點
                return min(poly[0] * poly[k] * poly[-1] + tri(poly[:k + 1]) + tri(poly[k:]) for k in range(1, len(poly) - 1))
            self.assertEqual(N['min_score_triangulation'](v), tri(tuple(v)), v)
            n = RNG.randint(2, 12)
            cuts = RNG.sample(range(1, n), RNG.randint(1, min(4, n - 1)))
            best = INF
            for order in itertools.permutations(cuts):
                pts, cost = [0, n], 0
                for c in order:
                    i = bisect.bisect_left(pts, c)
                    cost += pts[i] - pts[i - 1]
                    pts.insert(i, c)
                best = min(best, cost)
            self.assertEqual(N['min_cost_cut'](n, cuts), best, (n, cuts))

    def test_cpp(self):
        out = run_cpp(CH, '02_interval_dp', 'longestPalindromeSubseq', """
int main() {
    mt19937 rng(15);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 10 + 1; string s; for (int i = 0; i < n; i++) s += char('a' + rng() % 3);
        int best = 0;
        for (int m = 1; m < (1 << n); m++) { string t; for (int i = 0; i < n; i++) if (m >> i & 1) t += s[i]; string r(t.rbegin(), t.rend()); if (t == r) best = max(best, (int)t.size()); }
        if (longestPalindromeSubseq(s) != best) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A03(unittest.TestCase):
    def test_knapsacks(self):
        N = ns('03_knapsack_01')
        for _ in range(300):
            n = RNG.randint(1, 7)
            w = [RNG.randint(1, 6) for _ in range(n)]
            v = [RNG.randint(1, 20) for _ in range(n)]
            cap = RNG.randint(0, 15)
            want = max(sum(v[i] for i in s) for s in subsets(n) if sum(w[i] for i in s) <= cap)
            self.assertEqual(N['knapsack_2d'](w, v, cap), want)
            self.assertEqual(N['knapsack'](w, v, cap), want)

    def test_applications(self):
        N = ns('03_knapsack_01')
        for _ in range(300):
            a = rl(0, 8, 1, 8)
            n = len(a)
            sums = [sum(a[i] for i in s) for s in subsets(n)]
            self.assertEqual(N['can_partition'](a), sum(a) % 2 == 0 and sum(a) // 2 in sums)
            t = RNG.randint(-10, 10)
            ways = sum(1 for signs in itertools.product((1, -1), repeat=n) if sum(x * s for x, s in zip(a, signs)) == t)
            self.assertEqual(N['find_target_sum_ways'](a, t), ways, (a, t))
            stones = rl(1, 9, 1, 7)
            best = min(abs(sum(stones) - 2 * sum(stones[i] for i in s)) for s in subsets(len(stones)))
            self.assertEqual(N['last_stone_weight_ii'](stones), best)
            strs = [''.join(RNG.choice('01') for _ in range(RNG.randint(1, 3))) for _ in range(RNG.randint(1, 6))]
            m, nn = RNG.randint(0, 5), RNG.randint(0, 5)
            best = max(len(s) for s in subsets(len(strs))
                       if sum(strs[i].count('0') for i in s) <= m and sum(strs[i].count('1') for i in s) <= nn)
            self.assertEqual(N['find_max_form'](strs, m, nn), best)

    def test_cpp(self):
        out = run_cpp(CH, '03_knapsack_01', 'int knapsack', """
int main() {
    mt19937 rng(16);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 7 + 1, cap = rng() % 15; vector<int> w(n), v(n);
        for (int i = 0; i < n; i++) { w[i] = rng() % 6 + 1; v[i] = rng() % 20 + 1; }
        int best = 0;
        for (int m = 0; m < (1 << n); m++) { int ws = 0, vs = 0; for (int i = 0; i < n; i++) if (m >> i & 1) { ws += w[i]; vs += v[i]; } if (ws <= cap) best = max(best, vs); }
        if (knapsack(w, v, cap) != best) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A04(unittest.TestCase):
    def test_unbounded(self):
        N = ns('04_knapsack_unbounded')
        for _ in range(300):
            n = RNG.randint(1, 3)
            w = [RNG.randint(1, 5) for _ in range(n)]
            v = [RNG.randint(1, 10) for _ in range(n)]
            cap = RNG.randint(0, 12)
            best = 0
            for counts in itertools.product(*[range(cap // x + 1) for x in w]):
                if sum(c * x for c, x in zip(counts, w)) <= cap:
                    best = max(best, sum(c * y for c, y in zip(counts, v)))
            self.assertEqual(N['unbounded_knapsack'](w, v, cap), best)

    def test_coins(self):
        N = ns('04_knapsack_unbounded')
        for _ in range(300):
            coins = sorted(set(RNG.randint(1, 7) for _ in range(RNG.randint(1, 3))))
            amount = RNG.randint(0, 15)
            combos = [c for c in itertools.product(*[range(amount // x + 1) for x in coins]) if sum(k * x for k, x in zip(c, coins)) == amount]
            self.assertEqual(N['coin_change'](coins, amount), min((sum(c) for c in combos), default=-1))
            self.assertEqual(N['change'](amount, coins), len(combos))

            @lru_cache(None)
            def perms(x):
                return 1 if x == 0 else sum(perms(x - c) for c in coins if c <= x)
            self.assertEqual(N['combination_sum4'](coins, amount), perms(amount))
        for n in range(1, 60):
            want = next(k for k in range(1, 5) if any(sum(x * x for x in c) == n for c in itertools.combinations_with_replacement(range(1, 8), k)))
            self.assertEqual(N['num_squares'](n), want, n)

    def test_word_break(self):
        f = ns('04_knapsack_unbounded')['word_break_knapsack']
        for _ in range(300):
            t = ''.join(RNG.choice('ab') for _ in range(RNG.randint(1, 8)))
            words = list({''.join(RNG.choice('ab') for _ in range(RNG.randint(1, 3))) for _ in range(RNG.randint(1, 4))})

            @lru_cache(None)
            def ok(i):
                return i == len(t) or any(t.startswith(w, i) and ok(i + len(w)) for w in words)
            self.assertEqual(f(t, words), ok(0))

    def test_cpp(self):
        out = run_cpp(CH, '04_knapsack_unbounded', 'coinChange', """
int main() {
    mt19937 rng(17);
    for (int it = 0; it < 500; it++) {
        int k = rng() % 3 + 1, amount = rng() % 20; vector<int> c(k); for (auto& x : c) x = rng() % 7 + 1;
        vector<int> best(amount + 1, INT_MAX); best[0] = 0;
        for (int x = 1; x <= amount; x++) for (int y : c) if (y <= x && best[x - y] != INT_MAX) best[x] = min(best[x], best[x - y] + 1);
        int want = best[amount] == INT_MAX ? -1 : best[amount];
        if (coinChange(c, amount) != want) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A05(unittest.TestCase):
    def test_lcs_family(self):
        N = ns('05_sequence_dp')
        for _ in range(300):
            a = ''.join(RNG.choice('ab') for _ in range(RNG.randint(0, 7)))
            b = ''.join(RNG.choice('ab') for _ in range(RNG.randint(0, 7)))
            lcs = max(len(x) for x in subseqs(a) & subseqs(b))
            self.assertEqual(N['longest_common_subsequence'](a, b), lcs)
            self.assertEqual(N['lcs_one_row'](a, b), lcs)
            self.assertEqual(N['min_delete_distance'](a, b), len(a) + len(b) - 2 * lcs)
            x, y = rl(0, 3, 1, 6), rl(0, 3, 1, 6)
            self.assertEqual(N['max_uncrossed_lines'](x, y), max(len(s) for s in subseqs(tuple(x)) & subseqs(tuple(y))))

    def test_edit_distance(self):
        f = ns('05_sequence_dp')['min_distance']
        for _ in range(300):
            a = ''.join(RNG.choice('abc') for _ in range(RNG.randint(0, 6)))
            b = ''.join(RNG.choice('abc') for _ in range(RNG.randint(0, 6)))
            # 參考：從 a 出發做 BFS（每步插入、刪除、替換一個字元），限制字母與長度
            from collections import deque
            dist, q = {a: 0}, deque([a])
            while q:
                s = q.popleft()
                if s == b:
                    break
                nxt = set()
                for i in range(len(s) + 1):
                    for ch in 'abc':
                        nxt.add(s[:i] + ch + s[i:])
                for i in range(len(s)):
                    nxt.add(s[:i] + s[i + 1:])
                    for ch in 'abc':
                        nxt.add(s[:i] + ch + s[i + 1:])
                for t in nxt:
                    if len(t) <= 7 and t not in dist:
                        dist[t] = dist[s] + 1
                        q.append(t)
            self.assertEqual(f(a, b), dist[b], (a, b))

    def test_distinct_and_interleave(self):
        N = ns('05_sequence_dp')
        for _ in range(300):
            s = ''.join(RNG.choice('ab') for _ in range(RNG.randint(0, 8)))
            t = ''.join(RNG.choice('ab') for _ in range(RNG.randint(0, 3)))
            want = sum(1 for c in itertools.combinations(range(len(s)), len(t)) if ''.join(s[i] for i in c) == t)
            self.assertEqual(N['num_distinct'](s, t), want, (s, t))
            s1 = ''.join(RNG.choice('ab') for _ in range(RNG.randint(0, 4)))
            s2 = ''.join(RNG.choice('ab') for _ in range(RNG.randint(0, 4)))
            if RNG.random() < 0.5:
                pos = sorted(RNG.sample(range(len(s1) + len(s2)), len(s1)))
                it1, it2 = iter(s1), iter(s2)
                s3 = ''.join(next(it1) if i in pos else next(it2) for i in range(len(s1) + len(s2)))
            else:
                s3 = ''.join(RNG.choice('ab') for _ in range(RNG.randint(0, 8)))
            ok = len(s3) == len(s1) + len(s2) and any(
                ''.join(s3[i] for i in c) == s1 and ''.join(s3[i] for i in range(len(s3)) if i not in c) == s2
                for c in itertools.combinations(range(len(s3)), len(s1)))
            self.assertEqual(N['is_interleave'](s1, s2, s3), ok, (s1, s2, s3))

    def test_cpp(self):
        out = run_cpp(CH, '05_sequence_dp', 'longestCommonSubsequence', """
int main() {
    mt19937 rng(18);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 7, m = rng() % 7; string a, b;
        for (int i = 0; i < n; i++) a += char('a' + rng() % 2);
        for (int i = 0; i < m; i++) b += char('a' + rng() % 2);
        int best = 0;
        for (int x = 0; x < (1 << n); x++) { string s; for (int i = 0; i < n; i++) if (x >> i & 1) s += a[i];
            size_t p = 0; for (char ch : b) if (p < s.size() && s[p] == ch) p++; if (p == s.size()) best = max(best, (int)s.size()); }
        if (longestCommonSubsequence(a, b) != best) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


def monotone_paths(R, C):
    for moves in set(itertools.permutations('D' * (R - 1) + 'R' * (C - 1))):
        i = j = 0
        p = [(0, 0)]
        for m in moves:
            i, j = (i + 1, j) if m == 'D' else (i, j + 1)
            p.append((i, j))
        yield p


class A06(unittest.TestCase):
    def test_paths(self):
        N = ns('06_grid_matrix_dp')
        for m in range(1, 7):
            for n in range(1, 7):
                self.assertEqual(N['unique_paths'](m, n), math.comb(m + n - 2, m - 1))
        for _ in range(300):
            R, C = RNG.randint(1, 4), RNG.randint(1, 4)
            g = [[RNG.choice([0, 0, 0, 1]) for _ in range(C)] for _ in range(R)]
            want = sum(1 for p in monotone_paths(R, C) if all(g[i][j] == 0 for i, j in p))
            self.assertEqual(N['unique_paths_with_obstacles'](g), want, g)
            h = [[RNG.randint(0, 9) for _ in range(C)] for _ in range(R)]
            self.assertEqual(N['min_path_sum'](h), min(sum(h[i][j] for i, j in p) for p in monotone_paths(R, C)))

    def test_triangle_falling(self):
        N = ns('06_grid_matrix_dp')
        for _ in range(300):
            rows = RNG.randint(1, 6)
            tri = [[RNG.randint(-5, 9) for _ in range(r + 1)] for r in range(rows)]
            best = INF
            for choice in itertools.product((0, 1), repeat=rows - 1):
                i, s = 0, tri[0][0]
                for r, c in enumerate(choice, start=1):
                    i += c
                    s += tri[r][i]
                best = min(best, s)
            self.assertEqual(N['minimum_total']([row[:] for row in tri]), best)
            n = RNG.randint(1, 4)
            mat = [[RNG.randint(-5, 9) for _ in range(n)] for _ in range(n)]
            best = INF
            for start in range(n):
                for moves in itertools.product((-1, 0, 1), repeat=n - 1):
                    c, s, ok = start, mat[0][start], True
                    for r, d in enumerate(moves, start=1):
                        c += d
                        if not 0 <= c < n:
                            ok = False
                            break
                        s += mat[r][c]
                    if ok:
                        best = min(best, s)
            self.assertEqual(N['min_falling_path_sum'](mat), best)

    def test_cherry(self):
        f = ns('06_grid_matrix_dp')['cherry_pickup']
        for _ in range(150):
            n = RNG.randint(1, 4)
            g = [[RNG.choice([0, 1, 1, -1]) for _ in range(n)] for _ in range(n)]
            g[0][0] = RNG.choice([0, 1])
            g[-1][-1] = RNG.choice([0, 1])
            paths = [p for p in monotone_paths(n, n) if all(g[i][j] != -1 for i, j in p)]
            best = 0
            for p in paths:
                for q in paths:
                    best = max(best, sum(g[i][j] for i, j in set(p) | set(q)))
            self.assertEqual(f(g), best, g)

    def test_cpp(self):
        out = run_cpp(CH, '06_grid_matrix_dp', 'minPathSum', """
int main() {
    mt19937 rng(19);
    for (int it = 0; it < 300; it++) {
        int R = rng() % 4 + 1, C = rng() % 4 + 1; vector<vector<int>> g(R, vector<int>(C));
        for (auto& row : g) for (auto& x : row) x = rng() % 10;
        vector<vector<int>> d(R, vector<int>(C));
        for (int i = 0; i < R; i++) for (int j = 0; j < C; j++) {
            int best = (i == 0 && j == 0) ? 0 : INT_MAX;
            if (i) best = min(best, d[i - 1][j]); if (j) best = min(best, d[i][j - 1]);
            d[i][j] = best + g[i][j];
        }
        if (minPathSum(g) != d[R - 1][C - 1]) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A07(unittest.TestCase):
    def test_assignment_and_arrangement(self):
        N = ns('07_bitmask_dp')
        for _ in range(200):
            n = RNG.randint(1, 6)
            a, b = [RNG.randint(0, 15) for _ in range(n)], [RNG.randint(0, 15) for _ in range(n)]
            self.assertEqual(N['minimum_xor_sum'](a, b), min(sum(x ^ y for x, y in zip(a, p)) for p in itertools.permutations(b)))
        for n in range(1, 9):
            want = sum(1 for p in itertools.permutations(range(1, n + 1)) if all(x % i == 0 or i % x == 0 for i, x in enumerate(p, 1)))
            self.assertEqual(N['count_arrangement'](n), want)

    def test_partition_k(self):
        f = ns('07_bitmask_dp')['can_partition_k_subsets']
        for _ in range(300):
            a = rl(1, 6, 1, 8)
            k = RNG.randint(1, 4)
            want = False
            if sum(a) % k == 0:
                t = sum(a) // k
                for labels in itertools.product(range(k), repeat=len(a)):
                    if all(sum(x for x, l in zip(a, labels) if l == g) == t for g in range(k)):
                        want = True
                        break
            self.assertEqual(f(a, k), want, (a, k))

    def test_tsp(self):
        f = ns('07_bitmask_dp')['tsp']
        for _ in range(200):
            n = RNG.randint(1, 6)
            d = [[0 if i == j else RNG.randint(1, 9) for j in range(n)] for i in range(n)]
            best = min((sum(d[p[i]][p[i + 1]] for i in range(n - 1)) + d[p[-1]][0]) if n > 1 else 0
                       for p in ([0, *q] for q in itertools.permutations(range(1, n))))
            self.assertEqual(f(d), best, d)

    def test_visit_all(self):
        from collections import deque
        f = ns('07_bitmask_dp')['shortest_path_length']
        for _ in range(200):
            n = RNG.randint(1, 6)
            edges = {(i, RNG.randrange(i)) for i in range(1, n)} | {tuple(sorted(RNG.sample(range(n), 2))) for _ in range(RNG.randint(0, 3)) if n > 1}
            g = [[] for _ in range(n)]
            for a, b in edges:
                if b not in g[a]:
                    g[a].append(b)
                    g[b].append(a)
            # 參考：所有點對最短距離，再列舉拜訪順序（最短路徑在相鄰拜訪之間走最短路）
            dist = [[0] * n for _ in range(n)]
            for s in range(n):
                dd, q = {s: 0}, deque([s])
                while q:
                    u = q.popleft()
                    for v in g[u]:
                        if v not in dd:
                            dd[v] = dd[u] + 1
                            q.append(v)
                dist[s] = [dd[v] for v in range(n)]
            best = min(sum(dist[p[i]][p[i + 1]] for i in range(n - 1)) for p in itertools.permutations(range(n)))
            self.assertEqual(f(g), best, g)

    def test_cpp(self):
        out = run_cpp(CH, '07_bitmask_dp', 'minimumXORSum', """
int main() {
    mt19937 rng(20);
    for (int it = 0; it < 200; it++) {
        int n = rng() % 6 + 1; vector<int> a(n), b(n); for (auto& x : a) x = rng() % 16; for (auto& x : b) x = rng() % 16;
        vector<int> p(n); iota(p.begin(), p.end(), 0); int best = INT_MAX;
        do { int s = 0; for (int i = 0; i < n; i++) s += a[i] ^ b[p[i]]; best = min(best, s); } while (next_permutation(p.begin(), p.end()));
        if (minimumXORSum(a, b) != best) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


def rand_tree(TreeNode, n, lo=0, hi=9):
    if n == 0:
        return None, []
    nodes = [TreeNode(RNG.randint(lo, hi)) for _ in range(n)]
    for i in range(1, n):
        while True:
            p = nodes[RNG.randrange(i)]
            side = RNG.choice(('left', 'right'))
            if getattr(p, side) is None:
                setattr(p, side, nodes[i])
                break
    return nodes[0], nodes


def tree_adj(root):
    nodes, adj, stack = [], {}, [root] if root else []
    while stack:
        u = stack.pop()
        nodes.append(u)
        adj.setdefault(u, [])
        for c in (u.left, u.right):
            if c:
                adj[u].append(c)
                adj.setdefault(c, []).append(u)
                stack.append(c)
    return nodes, adj


class A08(unittest.TestCase):
    def test_rob_tree(self):
        N = ns('08_tree_dp')
        for _ in range(300):
            root, nodes = rand_tree(N['TreeNode'], RNG.randint(0, 9))
            _, adj = tree_adj(root)
            best = 0
            for s in subsets(len(nodes)):
                chosen = {nodes[i] for i in s}
                if all(v not in chosen for u in chosen for v in adj[u]):
                    best = max(best, sum(u.val for u in chosen))
            self.assertEqual(N['rob_tree'](root), best)

    def test_paths(self):
        N = ns('08_tree_dp')
        for _ in range(300):
            root, nodes = rand_tree(N['TreeNode'], RNG.randint(1, 9), -5, 9)
            _, adj = tree_adj(root)
            best_len, best_sum = 0, -INF
            for s in nodes:
                stack = [(s, None, 0, s.val)]
                while stack:
                    u, p, d, total = stack.pop()
                    best_len = max(best_len, d)
                    best_sum = max(best_sum, total)
                    for v in adj[u]:
                        if v is not p:
                            stack.append((v, u, d + 1, total + v.val))
            self.assertEqual(N['diameter_of_binary_tree'](root), best_len)
            self.assertEqual(N['max_path_sum'](root), best_sum)

    def test_cameras(self):
        N = ns('08_tree_dp')
        for _ in range(200):
            root, nodes = rand_tree(N['TreeNode'], RNG.randint(1, 9))
            _, adj = tree_adj(root)
            best = next(k for k in range(len(nodes) + 1)
                        for s in itertools.combinations(nodes, k)
                        if all(u in s or any(v in s for v in adj[u]) for u in nodes))
            self.assertEqual(N['min_camera_cover'](root), best)

    def test_sum_distances(self):
        from collections import deque
        f = ns('08_tree_dp')['sum_of_distances_in_tree']
        for _ in range(200):
            n = RNG.randint(1, 9)
            edges = [[i, RNG.randrange(i)] for i in range(1, n)]
            g = [[] for _ in range(n)]
            for a, b in edges:
                g[a].append(b)
                g[b].append(a)
            want = []
            for s in range(n):
                d, q = {s: 0}, deque([s])
                while q:
                    u = q.popleft()
                    for v in g[u]:
                        if v not in d:
                            d[v] = d[u] + 1
                            q.append(v)
                want.append(sum(d.values()))
            self.assertEqual(f(n, edges), want)

    def test_cpp(self):
        out = run_cpp(CH, '08_tree_dp', ('struct TreeNode', 'robTree'), """
int main() {
    // 一條鏈 1-2-3-4-5：最佳是 1+3+5 = 9
    TreeNode* a = new TreeNode(1); a->left = new TreeNode(2); a->left->left = new TreeNode(3);
    a->left->left->left = new TreeNode(4); a->left->left->left->left = new TreeNode(5);
    // 根 3，左 4（子 1、3），右 5（右子 1）：LeetCode 範例答案 9
    TreeNode* b = new TreeNode(3); b->left = new TreeNode(4); b->right = new TreeNode(5);
    b->left->left = new TreeNode(1); b->left->right = new TreeNode(3); b->right->right = new TreeNode(1);
    puts(robTree(a) == 9 && robTree(b) == 9 ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A09(unittest.TestCase):
    def brute(self, p, k=None, cooldown=False, fee=0):
        @lru_cache(None)
        def go(i, holding, trades, cool):
            if i == len(p):
                return 0
            best = go(i + 1, holding, trades, False)
            if holding:
                best = max(best, p[i] - fee + go(i + 1, False, trades, cooldown))
            elif not cool and (k is None or trades < k):
                best = max(best, -p[i] + go(i + 1, True, trades + 1, False))
            return best
        return go(0, False, 0, False)

    def test_all(self):
        N = ns('09_state_machine_dp')
        for _ in range(300):
            p = rl(0, 9, 1, 8)
            self.assertEqual(N['max_profit_unlimited'](p), self.brute(p))
            self.assertEqual(N['max_profit_once'](p), self.brute(p, 1))
            self.assertEqual(N['max_profit_twice'](p), self.brute(p, 2))
            k = RNG.randint(0, 4)
            self.assertEqual(N['max_profit_k'](k, p), self.brute(p, k))
            self.assertEqual(N['max_profit_cooldown'](p), self.brute(p, cooldown=True))
            fee = RNG.randint(0, 3)
            self.assertEqual(N['max_profit_fee'](p, fee), self.brute(p, fee=fee))

    def test_cpp(self):
        out = run_cpp(CH, '09_state_machine_dp', 'maxProfitK', """
int brute(const vector<int>& p, int i, bool h, int t, int k) {
    if (i == (int)p.size()) return 0;
    int b = brute(p, i + 1, h, t, k);
    if (h) b = max(b, p[i] + brute(p, i + 1, false, t, k));
    else if (t < k) b = max(b, -p[i] + brute(p, i + 1, true, t + 1, k));
    return b;
}
int main() {
    mt19937 rng(21);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 8 + 1, k = rng() % 4; vector<int> p(n); for (auto& x : p) x = rng() % 10;
        if (maxProfitK(k, p) != brute(p, 0, false, 0, k)) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A10(unittest.TestCase):
    def test_jumps(self):
        N = ns('10_dp_with_sliding_window')
        for _ in range(300):
            a = rl(-5, 9, 1, 9)
            k = RNG.randint(1, 4)

            @lru_cache(None)
            def best(i):
                if i == len(a) - 1:
                    return a[i]
                return a[i] + max(best(j) for j in range(i + 1, min(len(a), i + k + 1)))
            self.assertEqual(N['max_result'](a, k), best(0), (a, k))
            want = max(sum(a[i] for i in s) for s in subsets(len(a)) if s and all(y - x <= k for x, y in zip(s, s[1:])))
            self.assertEqual(N['constrained_subset_sum'](a, k), want, (a, k))

    def test_jump7(self):
        f = ns('10_dp_with_sliding_window')['can_reach']
        for _ in range(400):
            s = '0' + ''.join(RNG.choice('001') for _ in range(RNG.randint(1, 10)))
            lo = RNG.randint(1, 3)
            hi = RNG.randint(lo, 5)
            reach = {0}
            for j in range(1, len(s)):
                if s[j] == '0' and any(i in reach for i in range(j - hi, j - lo + 1)):
                    reach.add(j)
            self.assertEqual(f(s, lo, hi), len(s) - 1 in reach, (s, lo, hi))

    def test_cpp(self):
        out = run_cpp(CH, '10_dp_with_sliding_window', 'maxResult', """
int main() {
    mt19937 rng(22);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 9 + 1, k = rng() % 4 + 1; vector<int> a(n); for (auto& x : a) x = (int)(rng() % 15) - 5;
        vector<long long> d(n, LLONG_MIN); d[0] = a[0];
        for (int i = 1; i < n; i++) for (int j = max(0, i - k); j < i; j++) d[i] = max(d[i], d[j] + a[i]);
        if (maxResult(a, k) != d[n - 1]) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A11(unittest.TestCase):
    def test_lis_family(self):
        N = ns('11_dp_optimization')
        for _ in range(300):
            a = rl(0, 6, 1, 9)
            n = len(a)
            self.assertEqual(N['length_of_lis_fast'](a), max(len(s) for s in subsets(n) if all(a[x] < a[y] for x, y in zip(s, s[1:]))))
            want = [max(len(s) + 1 for s in subsets(i) if all(a[x] <= a[y] for x, y in zip(s + (i,), s[1:] + (i,)))) for i in range(n)]
            self.assertEqual(N['longest_obstacle_course'](a), want, a)
            env = [[RNG.randint(1, 5), RNG.randint(1, 5)] for _ in range(RNG.randint(1, 7))]
            best = max(len(c) for c in subsets(len(env)) for p in [sorted(c, key=lambda i: env[i])]
                       if all(env[x][0] < env[y][0] and env[x][1] < env[y][1] for x, y in zip(p, p[1:])))
            self.assertEqual(N['max_envelopes'](env), best, env)

    def test_mailboxes(self):
        f = ns('11_dp_optimization')['min_distance_mailboxes']
        for _ in range(200):
            houses = RNG.sample(range(1, 30), RNG.randint(1, 6))
            k = RNG.randint(1, len(houses))
            best = INF
            for boxes in itertools.combinations(range(0, 31), k):
                best = min(best, sum(min(abs(h - b) for b in boxes) for h in houses))
            self.assertEqual(f(houses, k), best, (houses, k))

    def test_cpp(self):
        out = run_cpp(CH, '11_dp_optimization', 'lengthOfLIS', """
int main() {
    mt19937 rng(23);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 10 + 1; vector<int> a(n); for (auto& x : a) x = rng() % 7;
        vector<int> d(n, 1); for (int i = 0; i < n; i++) for (int j = 0; j < i; j++) if (a[j] < a[i]) d[i] = max(d[i], d[j] + 1);
        if (lengthOfLIS(a) != *max_element(d.begin(), d.end())) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A12(unittest.TestCase):
    def test_digit_dp(self):
        N = ns('12_digit_dp')
        for n in list(range(1, 400)) + [RNG.randint(400, 30000) for _ in range(30)]:
            self.assertEqual(N['count_special_numbers'](n), sum(len(set(str(x))) == len(str(x)) for x in range(1, n + 1)), n)
            self.assertEqual(N['count_digit_one'](n), sum(str(x).count('1') for x in range(0, n + 1)), n)
            self.assertEqual(N['find_integers'](n), sum('11' not in bin(x) for x in range(0, n + 1)), n)
        for _ in range(60):
            ds = sorted(RNG.sample('123456789', RNG.randint(1, 4)))
            n = RNG.randint(1, 5000)
            self.assertEqual(N['at_most_n_given_digit_set'](ds, n), sum(set(str(x)) <= set(ds) for x in range(1, n + 1)), (ds, n))
        for _ in range(60):
            lo = RNG.randint(1, 2000)
            hi = RNG.randint(lo, 3000)
            self.assertEqual(N['count_special_in_range'](lo, hi), sum(len(set(str(x))) == len(str(x)) for x in range(lo, hi + 1)))


if __name__ == '__main__':
    unittest.main(verbosity=1)
