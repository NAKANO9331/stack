"""第 4 章（二分搜尋）文章程式碼的驗證：python3 tests/articles/test_ch04_articles.py"""
import bisect
import math
import os
import statistics
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '04'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(404)


def ns(name):
    return _ns(CH, name)


def rl(lo=-5, hi=9, nmin=1, nmax=9):
    return [RNG.randint(lo, hi) for _ in range(RNG.randint(nmin, nmax))]


class A00(unittest.TestCase):
    def test_bounds(self):
        N = ns('00_introduction')
        for _ in range(500):
            a = sorted(rl(0, 6, 0, 9))
            x = RNG.randint(-1, 7)
            self.assertEqual(N['lower_bound'](a, x), bisect.bisect_left(a, x))
            self.assertEqual(N['upper_bound'](a, x), bisect.bisect_right(a, x))
            self.assertEqual(N['count_of'](a, x), a.count(x))
        for _ in range(300):
            lo, hi = sorted(RNG.sample(range(-20, 20), 2))
            t = RNG.randint(lo - 2, hi + 2)
            self.assertEqual(N['first_true'](lo, hi, lambda v: v >= t), min(max(t, lo), hi))

    def test_cpp_template(self):
        out = run_cpp(CH, '00_introduction', 'firstTrue', """
int main() {
    mt19937 rng(5);
    for (int it = 0; it < 2000; it++) {
        long long lo = (long long)(rng() % 40) - 20, hi = lo + rng() % 40, t = (long long)(rng() % 60) - 30;
        long long want = min(max(t, lo), hi);
        if (firstTrue(lo, hi, [&](long long v) { return v >= t; }) != want) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A01(unittest.TestCase):
    def test_sorted_queries(self):
        N = ns('01_basic_search')
        for _ in range(500):
            a = sorted(rl(0, 8, 0, 9))
            t = RNG.randint(-1, 9)
            self.assertEqual(N['search_insert'](a, t), bisect.bisect_left(a, t))
            got = N['search_range'](a, t)
            want = [a.index(t), len(a) - 1 - a[::-1].index(t)] if t in a else [-1, -1]
            self.assertEqual(got, want)
            u = sorted(set(a))
            self.assertEqual(N['search'](u, t), u.index(t) if t in u else -1)
        for x in list(range(0, 300)) + [2**31 - 1, 10**12 + 7]:
            self.assertEqual(N['my_sqrt'](x), math.isqrt(x))

    def test_rotated(self):
        N = ns('01_basic_search')
        for _ in range(500):
            a = sorted(RNG.sample(range(-20, 20), RNG.randint(1, 9)))
            k = RNG.randrange(len(a))
            rot = a[k:] + a[:k]
            self.assertEqual(N['find_min'](rot), min(a), rot)
            t = RNG.randint(-21, 21)
            self.assertEqual(N['search_rotated'](rot, t), rot.index(t) if t in rot else -1, (rot, t))

    def test_peak(self):
        f = ns('01_basic_search')['find_peak_element']
        for _ in range(500):
            n = RNG.randint(1, 9)
            a = [RNG.randint(0, 5)]
            for _ in range(n - 1):
                a.append(RNG.choice([v for v in range(0, 6) if v != a[-1]]))
            i = f(a)
            left = a[i - 1] if i > 0 else -math.inf
            right = a[i + 1] if i + 1 < n else -math.inf
            self.assertTrue(a[i] > left and a[i] > right, (a, i))

    def test_matrix(self):
        f = ns('01_basic_search')['search_matrix']
        for _ in range(400):
            m, n = RNG.randint(1, 4), RNG.randint(1, 4)
            vals = sorted(RNG.sample(range(0, 40), m * n))
            mat = [vals[r * n:(r + 1) * n] for r in range(m)]
            t = RNG.randint(-1, 41)
            self.assertEqual(f(mat, t), t in vals)

    def test_cpp(self):
        out = run_cpp(CH, '01_basic_search', 'searchRange', """
int main() {
    mt19937 rng(6);
    for (int it = 0; it < 1000; it++) {
        int n = rng() % 9; vector<int> a(n); for (auto& x : a) x = rng() % 6; sort(a.begin(), a.end());
        int t = rng() % 7; int f = -1, l = -1;
        for (int i = 0; i < n; i++) if (a[i] == t) { if (f < 0) f = i; l = i; }
        auto r = searchRange(a, t);
        if (r[0] != f || r[1] != l) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A02(unittest.TestCase):
    def test_koko(self):
        f = ns('02_binary_search_on_answer')['min_eating_speed']
        for _ in range(400):
            piles = rl(1, 20, 1, 6)
            h = RNG.randint(len(piles), 25)
            want = next(k for k in range(1, max(piles) + 1) if sum(-(-p // k) for p in piles) <= h)
            self.assertEqual(f(piles, h), want, (piles, h))

    def greedy_parts(self, a, cap):
        count, s = 1, 0
        for x in a:
            if s + x > cap:
                count, s = count + 1, 0
            s += x
        return count

    def best_split(self, a, k):
        # 參考：枚舉所有切點組合（k 段）
        import itertools
        n = len(a)
        best = math.inf
        for cuts in itertools.combinations(range(1, n), k - 1):
            b = [0, *cuts, n]
            best = min(best, max(sum(a[b[i]:b[i + 1]]) for i in range(k)))
        return best

    def test_ship_and_split(self):
        N = ns('02_binary_search_on_answer')
        for _ in range(300):
            a = rl(1, 9, 1, 7)
            d = RNG.randint(1, len(a))
            want = min(self.best_split(a, kk) for kk in range(1, d + 1))
            self.assertEqual(N['ship_within_days'](a, d), want, (a, d))
            b = rl(0, 9, 1, 7)
            k = RNG.randint(1, len(b))
            self.assertEqual(N['split_array'](b, k), self.best_split(b, k), (b, k))

    def test_bouquets(self):
        f = ns('02_binary_search_on_answer')['min_days']
        for _ in range(400):
            bloom = rl(1, 12, 1, 9)
            m, k = RNG.randint(1, 4), RNG.randint(1, 3)

            def can(day):
                made = run = 0
                for b in bloom:
                    run = run + 1 if b <= day else 0
                    if run == k:
                        made, run = made + 1, 0
                return made >= m
            want = next((d for d in range(0, 14) if can(d)), -1)
            self.assertEqual(f(bloom, m, k), want, (bloom, m, k))

    def test_magnetic(self):
        import itertools
        f = ns('02_binary_search_on_answer')['max_distance']
        for _ in range(300):
            pos = RNG.sample(range(1, 30), RNG.randint(2, 7))
            m = RNG.randint(2, len(pos))
            want = max(min(b - a for a, b in zip(c, c[1:])) for c in itertools.combinations(sorted(pos), m))
            self.assertEqual(f(pos, m), want, (pos, m))

    def test_gas(self):
        f = ns('02_binary_search_on_answer')['minmax_gas_dist']
        for _ in range(200):
            st = sorted(RNG.sample(range(0, 40), RNG.randint(2, 6)))
            k = RNG.randint(1, 6)
            gaps = [b - a for a, b in zip(st, st[1:])]
            # 參考：貪心地每次把最大的段多切一份（每段平均切），結果就是最佳
            parts = [1] * len(gaps)
            for _ in range(k):
                i = max(range(len(gaps)), key=lambda j: gaps[j] / parts[j])
                parts[i] += 1
            want = max(g / p for g, p in zip(gaps, parts))
            self.assertAlmostEqual(f(st, k), want, places=6)

    def test_cpp(self):
        out = run_cpp(CH, '02_binary_search_on_answer', 'minEatingSpeed', """
int main() {
    mt19937 rng(7);
    for (int it = 0; it < 1000; it++) {
        int n = rng() % 6 + 1; vector<int> p(n); for (auto& x : p) x = rng() % 20 + 1;
        int h = n + rng() % 20, want = 1;
        while (true) { long long t = 0; for (int x : p) t += (x + want - 1) / want; if (t <= h) break; want++; }
        if (minEatingSpeed(p, h) != want) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A03(unittest.TestCase):
    def test_kth(self):
        N = ns('03_kth_element')
        for _ in range(500):
            a = rl(-5, 5, 1, 10)
            k = RNG.randint(1, len(a))
            want = sorted(a, reverse=True)[k - 1]
            self.assertEqual(N['find_kth_largest_heap'](a[:], k), want)
            self.assertEqual(N['find_kth_largest'](a, k), want)
            self.assertEqual(N['quickselect'](a[:], k), sorted(a)[k - 1])

    def test_top_k_frequent(self):
        f = ns('03_kth_element')['top_k_frequent']
        for _ in range(400):
            a = rl(0, 6, 1, 12)
            c = Counter(a)
            k = RNG.randint(1, len(c))
            got = f(a, k)
            self.assertEqual(len(got), k)
            self.assertEqual(len(set(got)), k)
            threshold = sorted(c.values(), reverse=True)[k - 1]
            self.assertTrue(all(c[x] >= threshold for x in got))
            self.assertTrue(all(c[x] <= min(c[y] for y in got) for x in c if x not in got))

    def test_matrix_kth(self):
        f = ns('03_kth_element')['kth_smallest_matrix']
        for _ in range(400):
            n = RNG.randint(1, 4)
            mat = [[0] * n for _ in range(n)]
            for r in range(n):
                for c in range(n):
                    base = max(mat[r - 1][c] if r else -5, mat[r][c - 1] if c else -5)
                    mat[r][c] = base + RNG.randint(0, 3)
            k = RNG.randint(1, n * n)
            self.assertEqual(f(mat, k), sorted(v for row in mat for v in row)[k - 1], (mat, k))

    def test_median_finder(self):
        M = ns('03_kth_element')['MedianFinder']
        for _ in range(200):
            mf, seen = M(), []
            for _ in range(RNG.randint(1, 12)):
                x = RNG.randint(-9, 9)
                mf.add_num(x)
                seen.append(x)
                self.assertEqual(mf.find_median(), statistics.median(seen))

    def test_two_arrays(self):
        f = ns('03_kth_element')['find_median_sorted_arrays']
        for _ in range(800):
            a, b = sorted(rl(-9, 9, 0, 6)), sorted(rl(-9, 9, 0, 6))
            if not a and not b:
                continue
            self.assertEqual(f(a, b), statistics.median(a + b), (a, b))

    def test_cpp(self):
        out = run_cpp(CH, '03_kth_element', 'findKthLargest', """
int main() {
    mt19937 rng(8);
    for (int it = 0; it < 1000; it++) {
        int n = rng() % 9 + 1, k = rng() % n + 1; vector<int> a(n); for (auto& x : a) x = (int)(rng() % 11) - 5;
        auto s = a; sort(s.rbegin(), s.rend());
        if (findKthLargest(a, k) != s[k - 1]) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


if __name__ == '__main__':
    unittest.main(verbosity=1)
