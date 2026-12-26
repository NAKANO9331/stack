"""第 2 章（演算法策略）文章程式碼的驗證：python3 tests/articles/test_ch02_articles.py"""
import itertools
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '02'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(202)


def ns(name):
    return _ns(CH, name)


def rl(lo=-5, hi=9, nmin=1, nmax=9):
    return [RNG.randint(lo, hi) for _ in range(RNG.randint(nmin, nmax))]


class A00(unittest.TestCase):
    def test_search_methods(self):
        N = ns('00_algorithm_overview')
        for _ in range(300):
            a = rl(0, 9, 0, 9)
            x = RNG.randint(0, 10)
            self.assertEqual(N['contains_linear'](a, x), x in a)
            self.assertEqual(N['contains_sorted'](N['build_sorted'](a), x), x in a)
            self.assertEqual(x in N['build_set'](a), x in a)

    def test_two_sum(self):
        f = ns('00_algorithm_overview')['two_sum']
        for _ in range(300):
            a = rl(-5, 9, 2, 9)
            i, j = sorted(RNG.sample(range(len(a)), 2))
            got = f(a, a[i] + a[j])
            self.assertTrue(got[0] < got[1] and a[got[0]] + a[got[1]] == a[i] + a[j])


class A01(unittest.TestCase):
    def test_sorts(self):
        N = ns('01_sorting')
        for _ in range(400):
            a = rl(-9, 9, 0, 12)
            for f in ('insertion_sort', 'merge_sort', 'quick_sort', 'heap_sort'):
                self.assertEqual(N[f](a), sorted(a), f)
            b = [x + 9 for x in a]
            self.assertEqual(N['counting_sort'](b, 18), sorted(b))
            self.assertEqual(N['count_inversions'](a), sum(a[i] > a[j] for i in range(len(a)) for j in range(i + 1, len(a))))

    def test_stability(self):
        N = ns('01_sorting')

        class Key:
            def __init__(self, k, tag):
                self.k, self.tag = k, tag

            def __lt__(self, o):
                return self.k < o.k

            def __le__(self, o):
                return self.k <= o.k

            def __gt__(self, o):
                return self.k > o.k
        for _ in range(100):
            items = [Key(RNG.randint(0, 3), i) for i in range(10)]
            for f in ('insertion_sort', 'merge_sort'):
                out = N[f](items)
                self.assertEqual([(x.k, x.tag) for x in out], sorted((x.k, x.tag) for x in items), f)

    def test_largest_number(self):
        f = ns('01_sorting')['largest_number']
        for _ in range(300):
            a = rl(0, 120, 1, 6)
            self.assertEqual(f(a), str(max(int(''.join(map(str, p))) for p in itertools.permutations(a))), a)
        self.assertEqual(f([0, 0]), '0')

    def test_cpp(self):
        out = run_cpp(CH, '01_sorting', 'void mergeSort', """
int main() {
    mt19937 rng(29);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 12; vector<int> a(n); for (auto& x : a) x = (int)(rng() % 21) - 10;
        auto b = a; vector<int> buf(n); mergeSort(a, 0, n, buf); sort(b.begin(), b.end());
        if (a != b) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A02(unittest.TestCase):
    def test_all(self):
        N = ns('02_brute_force')
        for _ in range(300):
            a = rl(-5, 5, 1, 8)
            w = N['max_subarray_brute'](a)
            self.assertEqual(N['max_subarray_quadratic'](a), w)
            self.assertEqual(N['max_subarray'](a), w)
            self.assertIsNone(N['check_against_brute'](N['max_subarray'], N['max_subarray_brute'], lambda: (rl(-5, 5, 1, 6),), 20))
        bad = N['check_against_brute'](lambda a: sum(a), lambda a: max(a), lambda: ([RNG.randint(1, 5) for _ in range(3)],), 20)
        self.assertIsNotNone(bad)
        for n in range(0, 6):
            subs = N['subsets'](list(range(n)))
            self.assertEqual(len(subs), 2 ** n)
            self.assertEqual(len({tuple(s) for s in subs}), 2 ** n)
        self.assertEqual(len(N['all_pairs']([1, 2, 3, 4])), 6)
        self.assertEqual(len(N['all_orders']([1, 2, 3])), 6)

    def test_requests(self):
        f = ns('02_brute_force')['maximum_requests']
        for _ in range(200):
            n = RNG.randint(1, 4)
            reqs = [[RNG.randrange(n), RNG.randrange(n)] for _ in range(RNG.randint(1, 7))]
            best = 0
            for k in range(len(reqs) + 1):
                for c in itertools.combinations(reqs, k):
                    bal = [0] * n
                    for a, b in c:
                        bal[a] -= 1
                        bal[b] += 1
                    if not any(bal):
                        best = max(best, k)
            self.assertEqual(f(n, reqs), best)


class A03(unittest.TestCase):
    def test_pow(self):
        N = ns('03_divide_and_conquer')
        for _ in range(300):
            x = RNG.choice([2.0, -1.5, 0.5, 3.0, 1.0001])
            n = RNG.randint(-20, 20)
            self.assertTrue(math.isclose(N['my_pow'](x, n), x ** n, rel_tol=1e-9))

    def test_majority_and_subarray(self):
        N = ns('03_divide_and_conquer')
        for _ in range(400):
            maj = RNG.randint(0, 3)
            n = RNG.randint(1, 9)
            a = [maj] * (n // 2 + 1) + [RNG.randint(0, 3) for _ in range(n - n // 2 - 1)]
            RNG.shuffle(a)
            self.assertEqual(N['majority_element'](a), maj)
            self.assertEqual(N['majority_vote'](a), maj)
            b = rl(-5, 5, 1, 9)
            self.assertEqual(N['max_subarray_dc'](b), max(sum(b[i:j]) for i in range(len(b)) for j in range(i + 1, len(b) + 1)))

    def test_parentheses(self):
        f = ns('03_divide_and_conquer')['diff_ways_to_compute']
        for _ in range(200):
            k = RNG.randint(1, 4)
            nums = [str(RNG.randint(0, 9)) for _ in range(k)]
            ops = [RNG.choice('+-*') for _ in range(k - 1)]
            expr = nums[0] + ''.join(o + v for o, v in zip(ops, nums[1:]))

            def allv(ns_, os_):
                if not os_:
                    return [int(ns_[0])]
                out = []
                for i, o in enumerate(os_):
                    for a in allv(ns_[:i + 1], os_[:i]):
                        for b in allv(ns_[i + 1:], os_[i + 1:]):
                            out.append(eval(f'{a}{o}({b})'))
                return out
            self.assertEqual(sorted(f(expr)), sorted(allv(nums, ops)), expr)

    def test_cpp(self):
        out = run_cpp(CH, '03_divide_and_conquer', 'double myPow', """
int main() {
    bool ok = true;
    for (int n = -15; n <= 15; n++) for (double x : {2.0, -1.5, 0.5, 3.0}) ok &= fabs(myPow(x, n) - pow(x, n)) <= 1e-9 * max(1.0, fabs(pow(x, n)));
    puts(ok ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A04(unittest.TestCase):
    def test_fib(self):
        N = ns('04_dynamic_programming')
        ref = [0, 1]
        for i in range(2, 40):
            ref.append(ref[-1] + ref[-2])
        for n in range(0, 40):
            if n <= 20:
                self.assertEqual(N['fib_naive'](n), ref[n])
            self.assertEqual(N['fib_memo'](n), ref[n])
            self.assertEqual(N['fib_table'](n), ref[n])
            self.assertEqual(N['fib'](n), ref[n])

    def test_min_path(self):
        N = ns('04_dynamic_programming')
        for _ in range(300):
            R, C = RNG.randint(1, 4), RNG.randint(1, 4)
            g = [[RNG.randint(0, 9) for _ in range(C)] for _ in range(R)]
            best = math.inf
            for moves in set(itertools.permutations('D' * (R - 1) + 'R' * (C - 1))):
                i = j = 0
                s = g[0][0]
                for m in moves:
                    i, j = (i + 1, j) if m == 'D' else (i, j + 1)
                    s += g[i][j]
                best = min(best, s)
            self.assertEqual(N['min_path_memo'](g), best)
            self.assertEqual(N['min_path_table'](g), best)


class A05(unittest.TestCase):
    def test_greedy_coins(self):
        f = ns('05_greedy')['greedy_coins']
        self.assertEqual(f([1, 5, 10, 50], 68), 6)
        self.assertEqual(f([1, 3, 4], 6), 3)

    def test_intervals_and_jumps(self):
        N = ns('05_greedy')
        for _ in range(300):
            iv = [sorted(RNG.sample(range(0, 15), 2)) for _ in range(RNG.randint(1, 7))]
            best = max(k for k in range(len(iv) + 1) for c in itertools.combinations(iv, k)
                       if all(a[1] <= b[0] or b[1] <= a[0] for a, b in itertools.combinations(c, 2)))
            self.assertEqual(N['erase_overlap_intervals'](iv), len(iv) - best, iv)
            a = rl(0, 3, 1, 9)
            reach = {0}
            for i in range(len(a)):
                if i in reach:
                    reach |= set(range(i, i + a[i] + 1))
            self.assertEqual(N['can_jump'](a), len(a) - 1 in reach)
            b = [RNG.randint(1, 3) for _ in range(RNG.randint(1, 9))]
            dist = [0] + [math.inf] * (len(b) - 1)
            for i in range(len(b)):
                for j in range(i + 1, min(len(b), i + b[i] + 1)):
                    dist[j] = min(dist[j], dist[i] + 1)
            self.assertEqual(N['jump'](b), dist[-1], b)

    def test_cpp(self):
        out = run_cpp(CH, '05_greedy', 'eraseOverlapIntervals', """
int main() {
    mt19937 rng(30);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 7 + 1; vector<vector<int>> v(n);
        for (auto& x : v) { int a = rng() % 15, b = rng() % 15; if (a == b) b++; x = {min(a, b), max(a, b)}; }
        int best = 0;
        for (int m = 0; m < (1 << n); m++) {
            bool ok = true; for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if ((m >> i & 1) && (m >> j & 1) && !(v[i][1] <= v[j][0] || v[j][1] <= v[i][0])) ok = false;
            if (ok) best = max(best, __builtin_popcount(m));
        }
        if (eraseOverlapIntervals(v) != n - best) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A06(unittest.TestCase):
    def norm(self, x):
        return sorted(tuple(sorted(s)) if not isinstance(s, str) else s for s in x)

    def test_subsets(self):
        N = ns('06_backtracking')
        for _ in range(200):
            a = rl(0, 3, 0, 6)
            all_subs = {tuple(sorted(c)) for k in range(len(a) + 1) for c in itertools.combinations(a, k)}
            got = N['subsets_with_dup'](a)
            self.assertEqual(len(got), len(all_subs))
            self.assertEqual(set(tuple(sorted(s)) for s in got), all_subs)
            u = list(set(a))
            got = N['subsets'](u)
            self.assertEqual(len(got), 2 ** len(u))
            self.assertEqual(set(tuple(sorted(s)) for s in got), {tuple(sorted(c)) for k in range(len(u) + 1) for c in itertools.combinations(u, k)})

    def test_combination_sum(self):
        f = ns('06_backtracking')['combination_sum']
        for _ in range(200):
            c = sorted(set(RNG.randint(1, 6) for _ in range(RNG.randint(1, 4))))
            t = RNG.randint(1, 12)
            want = {tuple(sorted(x)) for k in range(1, t + 1) for x in itertools.combinations_with_replacement(c, k) if sum(x) == t}
            got = f(c, t)
            self.assertEqual(len(got), len(want))
            self.assertEqual({tuple(sorted(x)) for x in got}, want)

    def test_permutations(self):
        N = ns('06_backtracking')
        for _ in range(200):
            a = rl(0, 2, 0, 5)
            got = N['permute_unique'](a)
            want = set(itertools.permutations(a))
            self.assertEqual(len(got), len(want))
            self.assertEqual({tuple(p) for p in got}, want)
            u = list(set(a))
            got = N['permute'](u)
            self.assertEqual(sorted(map(tuple, got)), sorted(itertools.permutations(u)))

    def test_queens(self):
        f = ns('06_backtracking')['solve_n_queens']
        counts = {1: 1, 2: 0, 3: 0, 4: 2, 5: 10, 6: 4, 7: 40, 8: 92}
        for n, c in counts.items():
            sols = f(n)
            self.assertEqual(len(sols), c)
            for b in sols:
                qs = [(r, row.index('Q')) for r, row in enumerate(b)]
                self.assertEqual(len({c for _, c in qs}), n)
                self.assertEqual(len({r - c for r, c in qs}), n)
                self.assertEqual(len({r + c for r, c in qs}), n)

    def test_sudoku(self):
        f = ns('06_backtracking')['solve_sudoku']
        puzzle = ["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"]
        board = [list(r) for r in puzzle]
        f(board)
        for r in range(9):
            self.assertEqual(sorted(board[r]), list('123456789'))
            self.assertEqual(sorted(board[i][r] for i in range(9)), list('123456789'))
        for br in range(3):
            for bc in range(3):
                self.assertEqual(sorted(board[br * 3 + i][bc * 3 + j] for i in range(3) for j in range(3)), list('123456789'))
        for r in range(9):
            for c in range(9):
                if puzzle[r][c] != '.':
                    self.assertEqual(board[r][c], puzzle[r][c])

    def test_cpp(self):
        out = run_cpp(CH, '06_backtracking', ('void combDfs', 'combinationSum'), """
int main() {
    auto r = combinationSum({2, 3, 6, 7}, 7);
    set<vector<int>> s(r.begin(), r.end());
    puts(s == set<vector<int>>{{2, 2, 3}, {7}} && r.size() == 2 ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A07(unittest.TestCase):
    def test_knapsack(self):
        f = ns('07_branch_and_bound')['knapsack_branch_and_bound']
        for _ in range(300):
            n = RNG.randint(1, 8)
            w = [RNG.randint(1, 9) for _ in range(n)]
            v = [RNG.randint(1, 20) for _ in range(n)]
            cap = RNG.randint(0, 25)
            want = max(sum(v[i] for i in c) for k in range(n + 1) for c in itertools.combinations(range(n), k) if sum(w[i] for i in c) <= cap)
            self.assertEqual(f(w, v, cap), want)

    def test_assignment_and_tsp(self):
        N = ns('07_branch_and_bound')
        for _ in range(200):
            n = RNG.randint(1, 6)
            cost = [[RNG.randint(1, 20) for _ in range(n)] for _ in range(n)]
            self.assertEqual(N['assignment_branch_and_bound'](cost), min(sum(cost[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n))))
            d = [[0 if i == j else RNG.randint(1, 20) for j in range(n)] for i in range(n)]
            want = min((sum(d[p[i]][p[i + 1]] for i in range(n - 1)) + d[p[-1]][0]) if n > 1 else 0
                       for p in ([0, *q] for q in itertools.permutations(range(1, n))))
            self.assertEqual(N['tsp_branch_and_bound'](d), want, d)


if __name__ == '__main__':
    unittest.main(verbosity=1)
