"""第 12 章（數論）文章程式碼的驗證：python3 tests/articles/test_ch12_articles.py"""
import math
import os
import re
import sys
import unittest
from fractions import Fraction
from functools import reduce

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '12'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(1212)
MOD = 10**9 + 7


def ns(name):
    return _ns(CH, name)


def brute_prime(n):
    return n >= 2 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def brute_factor(n):
    out, p = {}, 2
    while n > 1:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
        p += 1
    return sorted(out.items())


def brute_phi(n):
    return sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)


class A00(unittest.TestCase):
    def test_factorial(self):
        N = ns('00_introduction')
        for n in list(range(0, 30)) + [1000]:
            self.assertEqual(N['factorial_mod'](n), math.factorial(n) % MOD)


class A01(unittest.TestCase):
    def test_all(self):
        N = ns('01_modular_arithmetic')
        for _ in range(300):
            a, b, m = RNG.randint(-10**6, 10**6), RNG.randint(-10**6, 10**6), RNG.randint(1, 1000)
            self.assertEqual(N['sub_mod'](a, b, m), (a - b) % m)
            digits = str(RNG.randint(0, 10**40))
            self.assertEqual(N['big_mod'](digits, m), int(digits) % m)
            self.assertEqual(N['divisibility_array'](digits, m),
                             [1 if int(digits[:i + 1]) % m == 0 else 0 for i in range(len(digits))])
            t = [RNG.randint(1, 500) for _ in range(RNG.randint(1, 30))]
            want = sum(1 for i in range(len(t)) for j in range(i + 1, len(t)) if (t[i] + t[j]) % 60 == 0)
            self.assertEqual(N['num_pairs_divisible_by_60'](t), want)
        for k in range(1, 200):
            want, r = -1, 0
            for L in range(1, 1000):
                r = r * 10 + 1
                if r % k == 0:
                    want = L
                    break
            self.assertEqual(N['smallest_repunit_div_by_k'](k), want, k)
        C = N['pascal_mod'](30, 97)
        for i in range(31):
            for j in range(i + 1):
                self.assertEqual(C[i][j], math.comb(i, j) % 97)

    def test_cpp(self):
        out = run_cpp(CH, '01_modular_arithmetic', 'subMod', """
int main() { cout << subMod(3, 10, 7) << ' ' << subMod(-20, 5, 6) << ' ' << subMod(10, 3, 7) << endl; }
""")
        self.assertEqual(out.split(), [str((3 - 10) % 7), str((-25) % 6), '0'])


class A02(unittest.TestCase):
    def test_all(self):
        N = ns('02_gcd_lcm')
        for _ in range(500):
            a, b = RNG.randint(1, 10**9), RNG.randint(1, 10**9)
            self.assertEqual(N['gcd'](a, b), math.gcd(a, b))
            self.assertEqual(N['lcm'](a, b), a * b // math.gcd(a, b))
            nums = [RNG.randint(1, 1000) for _ in range(RNG.randint(1, 10))]
            self.assertEqual(N['find_gcd'](nums), math.gcd(min(nums), max(nums)))
            self.assertEqual(N['is_good_array'](nums), reduce(math.gcd, nums) == 1)
            deck = [RNG.randint(0, 4) for _ in range(RNG.randint(1, 16))]
            cnt = [deck.count(v) for v in set(deck)]
            want = any(all(c % X == 0 for c in cnt) for X in range(2, len(deck) + 1))
            self.assertEqual(N['has_groups_size_x'](deck), want)
            terms = [Fraction(RNG.choice([-1, 1]) * RNG.randint(1, 10), RNG.randint(1, 10)) for _ in range(RNG.randint(1, 6))]
            expr = ''
            for i, f in enumerate(terms):
                num, den = f.numerator, f.denominator
                k = RNG.randint(1, 3)                  # 不一定是最簡分數
                sign = '-' if num < 0 else ('+' if i else RNG.choice(['', '+']))
                expr += f'{sign}{abs(num) * k}/{den * k}'
            s = sum(terms)
            self.assertEqual(N['fraction_addition'](expr), f'{s.numerator}/{s.denominator}', expr)

    def test_jug(self):
        N = ns('02_gcd_lcm')
        for x in range(0, 9):
            for y in range(0, 9):
                if x == 0 and y == 0:
                    continue
                # BFS 暴力：狀態 (a, b)
                seen, stack = {(0, 0)}, [(0, 0)]
                while stack:
                    a, b = stack.pop()
                    pour1 = min(a, y - b)
                    pour2 = min(b, x - a)
                    for s in ((x, b), (a, y), (0, b), (a, 0), (a - pour1, b + pour1), (a + pour2, b - pour2)):
                        if s not in seen:
                            seen.add(s)
                            stack.append(s)
                reach = {a + b for a, b in seen}
                for t in range(0, 20):
                    self.assertEqual(N['can_measure_water'](x, y, t), t in reach, (x, y, t))

    def test_cpp(self):
        out = run_cpp(CH, '02_gcd_lcm', 'gcdLL', """
int main() { cout << gcdLL(252, 105) << ' ' << lcmLL(4, 6) << ' ' << lcmLL(1000000000LL, 999999999LL) << endl; }
""")
        self.assertEqual(out.split(), ['21', '12', str(10**9 * 999999999)])


class A03(unittest.TestCase):
    def test_prime(self):
        N = ns('03_prime')
        sv = N['sieve'](500)
        for n in range(0, 501):
            self.assertEqual(N['is_prime'](n), brute_prime(n), n)
            self.assertEqual(sv[n], brute_prime(n), n)
        self.assertEqual(N['sieve'](0), [False])
        self.assertEqual(N['sieve'](1), [False, False])
        primes, spf = N['linear_sieve'](500)
        self.assertEqual(primes, [n for n in range(501) if brute_prime(n)])
        for x in range(2, 501):
            self.assertEqual(spf[x], brute_factor(x)[0][0])
            self.assertEqual(N['factorize'](x), brute_factor(x))
            self.assertEqual(N['factorize_with_spf'](x, spf), brute_factor(x))
            self.assertEqual(N['count_divisors'](x), sum(1 for d in range(1, x + 1) if x % d == 0))
        for n in range(0, 200):
            self.assertEqual(N['count_primes'](n), sum(1 for k in range(n) if brute_prime(k)))
        self.assertEqual(N['factorize'](2 * 999983), [(2, 1), (999983, 1)])

    def test_problems(self):
        N = ns('03_prime')
        for _ in range(200):
            nums = [RNG.randint(2, 300) for _ in range(RNG.randint(1, 8))]
            prod = math.prod(nums)
            self.assertEqual(N['distinct_prime_factors'](nums), len(brute_factor(prod)))
            L = RNG.randint(1, 200)
            R = RNG.randint(L, 260)
            ps = [x for x in range(L, R + 1) if brute_prime(x)]
            pairs = sorted(zip(ps, ps[1:]), key=lambda p: (p[1] - p[0], p[0]))
            self.assertEqual(N['closest_primes'](L, R), list(pairs[0]) if pairs else [-1, -1])
        for n in range(-5, 300):
            m = n
            if m > 0:
                for p in (2, 3, 5):
                    while m % p == 0:
                        m //= p
            self.assertEqual(N['is_ugly'](n), n > 0 and m == 1, n)
        for _ in range(100):
            nums = RNG.sample(range(1, 200), RNG.randint(1, 15))
            parent = list(range(len(nums)))

            def f(x):
                while parent[x] != x:
                    x = parent[x]
                return x
            for i in range(len(nums)):
                for j in range(i):
                    if math.gcd(nums[i], nums[j]) > 1:
                        parent[f(i)] = f(j)
            from collections import Counter
            want = max(Counter(f(i) for i in range(len(nums))).values())
            self.assertEqual(N['largest_component_size'](nums), want, nums)

    def test_cpp(self):
        out = run_cpp(CH, '03_prime', ('isPrime', 'factorize'), """
int main() {
    int c = 0;
    for (int i = 0; i <= 1000; i++) c += isPrime(i);
    auto sv = sieve(1000);
    int c2 = 0;
    for (int i = 0; i <= 1000; i++) c2 += sv[i];
    auto f = factorize(360);
    cout << c << ' ' << c2 << ' ';
    for (auto [p, e] : f) cout << p << '^' << e << ' ';
    cout << endl;
}
""")
        self.assertEqual(out.split(), ['168', '168', '2^3', '3^2', '5^1'])


class A04(unittest.TestCase):
    def test_power(self):
        N = ns('04_fast_power')
        for _ in range(500):
            a, n, m = RNG.randint(-10**9, 10**9), RNG.randint(0, 10**6), RNG.randint(1, 10**9)
            self.assertEqual(N['power_mod'](a, n, m), pow(a, n, m))
        self.assertEqual(N['power_mod'](5, 0, 1), 0)
        for x in (2.0, 0.5, -1.5, 1.0001):
            for n in range(-10, 11):
                self.assertAlmostEqual(N['my_pow'](x, n), x ** n, places=9)
        for _ in range(100):
            a = RNG.randint(1, 2**31 - 1)
            b = [RNG.randint(0, 9) for _ in range(RNG.randint(1, 30))]
            b[0] = max(b[0], 1)
            e = int(''.join(map(str, b)))
            self.assertEqual(N['super_pow'](a, b), pow(a, e, 1337))
        for n in range(1, 30):
            want = 5 ** ((n + 1) // 2) * 4 ** (n // 2) % MOD
            self.assertEqual(N['count_good_numbers'](n), want)
        self.assertEqual(N['mod_inverse'](3, 7), 5)
        for _ in range(200):
            a = RNG.randint(1, MOD - 1)
            self.assertEqual(a * N['mod_inverse'](a, MOD) % MOD, 1)

    def test_comb_and_matrix(self):
        N = ns('04_fast_power')
        cb = N['Comb'](200)
        for n in range(0, 201, 7):
            for k in range(-1, n + 2):
                want = math.comb(n, k) % MOD if 0 <= k <= n else 0
                self.assertEqual(cb.C(n, k), want)
        cb = N['Comb'](12, 13)                  # 文章提醒：n 必須 < mod
        self.assertEqual(cb.C(10, 3), math.comb(10, 3) % 13)
        for m in range(1, 8):
            for n in range(1, 8):
                self.assertEqual(N['unique_paths_mod'](m, n), math.comb(m + n - 2, m - 1))
        fib = [0, 1]
        for _ in range(200):
            fib.append(fib[-1] + fib[-2])
        for n in range(0, 200):
            self.assertEqual(N['fib_mod'](n), fib[n] % MOD)
        trib = [0, 1, 1]
        for _ in range(100):
            trib.append(trib[-1] + trib[-2] + trib[-3])
        for n in range(0, 100):
            self.assertEqual(N['tribonacci_mod'](n), trib[n] % MOD, n)
        moves = N['KNIGHT']
        for n in range(1, 12):
            dp = [1] * 10
            for _ in range(n - 1):
                dp = [sum(dp[j] for j in moves[i]) for i in range(10)]
            self.assertEqual(N['knight_dialer'](n), sum(dp) % MOD, n)
        self.assertEqual(N['knight_dialer'](3131), 136006598)   # LeetCode 935 範例

    def test_cpp(self):
        out = run_cpp(CH, '04_fast_power', 'powerMod', """
int main() {
    Comb c(100);
    cout << powerMod(2, 10, 1000) << ' ' << powerMod(-3, 3, 7) << ' ' << powerMod(5, 0, 1) << ' '
         << powerMod(123456789, 1000000006, 1000000007) << ' ' << c.C(10, 3) << ' ' << c.C(100, 50) << ' ' << c.C(3, 5) << endl;
}
""")
        self.assertEqual(out.split(), ['24', str(pow(-3, 3, 7)), '0', '1', '120', str(math.comb(100, 50) % MOD), '0'])


class A05(unittest.TestCase):
    def test_phi(self):
        N = ns('05_euler_phi')
        ps = N['phi_sieve'](400)
        for n in range(1, 401):
            self.assertEqual(N['phi'](n), brute_phi(n), n)
            self.assertEqual(ps[n], brute_phi(n), n)
            self.assertEqual(N['gcd_sum'](n), sum(math.gcd(k, n) for k in range(1, n + 1)), n)
            self.assertEqual(sum(brute_phi(d) for d in range(1, n + 1) if n % d == 0), n)
        for n in range(0, 40):
            want = len({Fraction(a, b) for b in range(2, n + 1) for a in range(1, b)})
            self.assertEqual(N['count_simplified_fractions'](n), want)
        for _ in range(200):
            a = RNG.randint(1, 3000)
            b = [RNG.randint(0, 9) for _ in range(RNG.randint(1, 8))]
            e = int(''.join(map(str, b)))
            self.assertEqual(N['super_pow_euler'](a, b), pow(a, e, 1337), (a, b))
        for a in (7, 191, 1337, 14):
            for e in list(range(0, 3000, 37)) + [1140, 2280, 1140 * 7]:
                self.assertEqual(N['super_pow_euler'](a, [int(c) for c in str(e)]), pow(a, e, 1337), (a, e))

    def test_cpp(self):
        out = run_cpp(CH, '05_euler_phi', 'phi', """
int main() { for (long long n : {1LL, 12LL, 97LL, 1000000007LL, 36LL}) cout << phi(n) << ' '; cout << endl; }
""")
        self.assertEqual(out.split(), ['1', '4', '96', '1000000006', '12'])


class A06(unittest.TestCase):
    def test_ext(self):
        N = ns('06_extended_euclidean')
        for f in (N['ext_gcd'], N['ext_gcd_iter']):
            for _ in range(500):
                a, b = RNG.randint(0, 10**6), RNG.randint(0, 10**6)
                g, x, y = f(a, b)
                self.assertEqual(g, math.gcd(a, b))
                self.assertEqual(a * x + b * y, g)
        self.assertEqual(N['ext_gcd'](240, 46), (2, -9, 47))

    def test_congruence(self):
        N = ns('06_extended_euclidean')
        for _ in range(500):
            m = RNG.randint(1, 60)
            a, c = RNG.randint(0, 200), RNG.randint(0, 200)
            sols = [x for x in range(m) if (a * x - c) % m == 0]
            got = N['solve_linear_congruence'](a, c, m)
            if not sols:
                self.assertIsNone(got, (a, c, m))
            else:
                x, step = got
                self.assertEqual(sorted({(x + k * step) % m for k in range(m)}), sols, (a, c, m))
                self.assertEqual(x, sols[0])
            inv = N['mod_inverse_any'](a, m)
            if math.gcd(a, m) == 1:
                self.assertEqual(a * inv % m, 1 % m)
                self.assertTrue(0 <= inv < m)
            else:
                self.assertIsNone(inv)

    def test_crt(self):
        N = ns('06_extended_euclidean')
        self.assertEqual(N['crt']([2, 3, 2], [3, 5, 7]), (23, 105))
        for _ in range(500):
            k = RNG.randint(1, 3)
            ms = [RNG.randint(1, 12) for _ in range(k)]
            rs = [RNG.randint(0, m - 1) for m in ms]
            L = reduce(lambda a, b: a * b // math.gcd(a, b), ms)
            sols = [x for x in range(L) if all(x % m == r for m, r in zip(ms, rs))]
            got = N['crt'](rs, ms)
            if not sols:
                self.assertIsNone(got)
            else:
                self.assertEqual(got, (sols[0], L))
        for _ in range(300):
            x, y = RNG.randint(1, 20), RNG.randint(1, 20)
            t = RNG.randint(0, 45)
            plan = N['jug_plan'](x, y, t)
            ok = t <= x + y and t % math.gcd(x, y) == 0
            self.assertEqual(plan is not None, ok)
            if plan:
                self.assertEqual(x * plan[0] + y * plan[1], t)
        for _ in range(300):
            m1, m2 = RNG.randint(1, 15), RNG.randint(1, 15)
            r1, r2 = RNG.randint(0, 30), RNG.randint(0, 30)
            want = next((t for t in range(max(r1, r2), max(r1, r2) + m1 * m2 + 1)
                         if t >= r1 and t >= r2 and (t - r1) % m1 == 0 and (t - r2) % m2 == 0), -1)
            self.assertEqual(N['first_common_time'](r1, m1, r2, m2), want, (r1, m1, r2, m2))

    def test_cpp(self):
        out = run_cpp(CH, '06_extended_euclidean', 'extGcd', """
int main() {
    long long x, y;
    long long g = extGcd(240, 46, x, y);
    cout << g << ' ' << x << ' ' << y << ' ' << modInverse(3, 11) << ' ' << modInverse(-3, 11) << ' ' << modInverse(4, 8) << endl;
}
""")
        self.assertEqual(out.split(), ['2', '-9', '47', '4', '7', '-1'])


class A07(unittest.TestCase):
    def test_mobius(self):
        N = ns('07_advanced_topics')
        mu = N['mobius_sieve'](300)
        for n in range(1, 301):
            f = brute_factor(n)
            want = 0 if any(e > 1 for _, e in f) else (-1) ** len(f)
            self.assertEqual(mu[n], want, n)
        for n in range(1, 60):
            want = sum(1 for a in range(1, n + 1) for b in range(1, n + 1) if math.gcd(a, b) == 1)
            self.assertEqual(N['count_coprime_pairs'](n), want)
        for _ in range(100):
            nums = [RNG.randint(1, 60) for _ in range(RNG.randint(1, 20))]
            want = sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums)) if math.gcd(nums[i], nums[j]) == 1)
            self.assertEqual(N['coprime_pairs_in_array'](nums), want, nums)

    def test_segmented_and_mr(self):
        N = ns('07_advanced_topics')
        for _ in range(200):
            L = RNG.randint(1, 3000)
            R = L + RNG.randint(0, 300)
            self.assertEqual(N['segmented_sieve'](L, R), [x for x in range(L, R + 1) if brute_prime(x)])
        for L, R in ((1, 1), (1, 2), (2, 3), (1, 100), (4, 4)):
            self.assertEqual(N['segmented_sieve'](L, R), [x for x in range(L, R + 1) if brute_prime(x)])
        for n in range(0, 5000):
            self.assertEqual(N['is_prime_mr'](n), brute_prime(n), n)
        self.assertTrue(N['is_prime_mr'](2**61 - 1))
        for c in (561, 41041, 3215031751, 3825123056546413051, (2**31 - 1) * (2**61 - 1)):
            self.assertFalse(N['is_prime_mr'](c), c)
        for p in (999999999989, 1000000007, 998244353, 18446744073709551557):
            self.assertTrue(N['is_prime_mr'](p), p)

    def test_cpp(self):
        out = run_cpp(CH, '07_advanced_topics', 'isPrimeMR', """
int main() {
    int c = 0;
    for (u64 i = 0; i <= 10000; i++) c += isPrimeMR(i);
    cout << c << ' ' << isPrimeMR((1ULL << 61) - 1) << ' ' << isPrimeMR(3825123056546413051ULL) << ' '
         << isPrimeMR(18446744073709551557ULL) << endl;
}
""")
        self.assertEqual(out.split(), ['1229', '1', '0', '1'])


if __name__ == '__main__':
    unittest.main(verbosity=1)
