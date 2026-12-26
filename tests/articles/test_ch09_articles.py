"""第 9 章（位元運算）文章程式碼的驗證：python3 tests/articles/test_ch09_articles.py"""
import itertools
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '09'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(909)


def ns(name):
    return _ns(CH, name)


def int32(x):
    x &= 0xFFFFFFFF
    return x - (1 << 32) if x >> 31 else x


class A00(unittest.TestCase):
    def test_basics(self):
        N = ns('00_introduction')
        for _ in range(300):
            x = RNG.randint(0, 255)
            s = N['to_binary'](x)
            self.assertEqual(len(s), 8)
            self.assertEqual(N['from_binary'](s), x)
            i = RNG.randrange(8)
            self.assertEqual(N['bit_at'](x, i), int(s[7 - i]))
            y = RNG.randint(-2**40, 2**40)
            self.assertEqual(N['to_int32'](y), int32(y))
            self.assertEqual(N['to_uint32'](y), y % 2**32)

    def test_words(self):
        N = ns('00_introduction')
        for _ in range(300):
            words = [''.join(RNG.choice('abcdef') for _ in range(RNG.randint(1, 4))) for _ in range(RNG.randint(1, 6))]
            want = max([len(a) * len(b) for a, b in itertools.combinations(words, 2) if not set(a) & set(b)], default=0)
            self.assertEqual(N['max_product'](words), want)


class A01(unittest.TestCase):
    def test_ops(self):
        N = ns('01_bitwise_operations')
        self.assertEqual((N['is_even'], N['shift']), (True, 8))
        for _ in range(500):
            x = RNG.randint(0, 2**16)
            i = RNG.randrange(17)
            self.assertEqual(N['get_bit'](x, i), (x // 2**i) % 2)
            self.assertEqual(N['set_bit'](x, i) | x, N['set_bit'](x, i))
            self.assertEqual(N['get_bit'](N['set_bit'](x, i), i), 1)
            self.assertEqual(N['get_bit'](N['clear_bit'](x, i), i), 0)
            self.assertEqual(N['toggle_bit'](N['toggle_bit'](x, i), i), x)
            if x:
                low = 1
                while not x & low:
                    low *= 2
                self.assertEqual(N['lowbit'](x), low)
                self.assertEqual(N['drop_lowest'](x), x - low)
            self.assertEqual(N['is_power_of_two'](x), x > 0 and bin(x).count('1') == 1)
            self.assertEqual(N['hamming_weight'](x), bin(x).count('1'))
            y = RNG.randint(0, 2**16)
            self.assertEqual(N['hamming_distance'](x, y), sum(a != b for a, b in zip(format(x, '017b'), format(y, '017b'))))
        self.assertEqual(N['count_bits'](40), [bin(i).count('1') for i in range(41)])

    def test_xor(self):
        N = ns('01_bitwise_operations')
        for _ in range(300):
            vals = RNG.sample(range(-50, 50), RNG.randint(1, 6))
            single = vals[0]
            arr = [single] + vals[1:] * 2
            RNG.shuffle(arr)
            self.assertEqual(N['single_number'](arr), single)
            n = RNG.randint(1, 10)
            miss = RNG.randint(0, n)
            arr = [v for v in range(n + 1) if v != miss]
            RNG.shuffle(arr)
            self.assertEqual(N['missing_number'](arr), miss)

    def test_cpp(self):
        out = run_cpp(CH, '01_bitwise_operations', 'hammingWeight', """
int main() { mt19937 rng(39); for (int i = 0; i < 10000; i++) { unsigned x = rng(); if (hammingWeight(x) != __builtin_popcount(x)) { puts("FAIL"); return 1; } } puts("OK"); }
""")
        self.assertEqual(out.strip(), 'OK')


class A02(unittest.TestCase):
    def test_subsets(self):
        N = ns('02_advanced_bitwise')
        for n in range(0, 6):
            subs = N['all_subsets'](list(range(n)))
            self.assertEqual(len({tuple(s) for s in subs}), 2 ** n)
        for mask in range(0, 256):
            got = N['submasks'](mask)
            want = sorted((s for s in range(256) if s & ~mask == 0), reverse=True)
            self.assertEqual(got, want)

    def test_single_numbers(self):
        N = ns('02_advanced_bitwise')
        for _ in range(300):
            vals = RNG.sample(range(-2**31, 2**31), RNG.randint(1, 5))
            arr = [vals[0]] + vals[1:] * 3
            RNG.shuffle(arr)
            self.assertEqual(N['single_number_ii'](arr), vals[0])
            vals = RNG.sample(range(-100, 100), RNG.randint(2, 6))
            arr = vals[:2] + vals[2:] * 2
            RNG.shuffle(arr)
            self.assertEqual(N['single_number_iii'](arr), sorted(vals[:2]))

    def test_range_and_pairs(self):
        N = ns('02_advanced_bitwise')
        for _ in range(300):
            l = RNG.randint(0, 300)
            r = l + RNG.randint(0, 40)
            want = l
            for v in range(l, r + 1):
                want &= v
            self.assertEqual(N['range_bitwise_and'](l, r), want)
            a = [RNG.randint(0, 64) for _ in range(RNG.randint(0, 8))]
            self.assertEqual(N['sum_pair_xor'](a), sum(x ^ y for x, y in itertools.combinations(a, 2)))
            qs = [sorted((RNG.randrange(len(a)), RNG.randrange(len(a)))) for _ in range(4)] if a else []
            want = []
            for l2, r2 in qs:
                v = 0
                for x in a[l2:r2 + 1]:
                    v ^= x
                want.append(v)
            self.assertEqual(N['xor_queries'](a, qs), want)

    def test_cpp(self):
        out = run_cpp(CH, '02_advanced_bitwise', 'rangeBitwiseAnd', """
int main() { mt19937 rng(40); for (int i = 0; i < 3000; i++) { int l = rng() % 1000, r = l + rng() % 50; int w = l; for (int v = l; v <= r; v++) w &= v; if (rangeBitwiseAnd(l, r) != w) { puts("FAIL"); return 1; } } puts("OK"); }
""")
        self.assertEqual(out.strip(), 'OK')


class A03(unittest.TestCase):
    def test_helpers(self):
        N = ns('03_bit_library')
        for _ in range(500):
            x = RNG.randint(1, 2**40)
            self.assertEqual(N['popcount'](x), bin(x).count('1'))
            self.assertEqual(N['highest_bit'](x), len(bin(x)) - 3)
            self.assertEqual(N['lowest_bit_index'](x), len(bin(x)) - bin(x).rfind('1') - 1)

    def test_reachability(self):
        N = ns('03_bit_library')
        for _ in range(300):
            a = [RNG.randint(1, 9) for _ in range(RNG.randint(1, 7))]
            sums = {sum(c) for k in range(len(a) + 1) for c in itertools.combinations(a, k)}
            self.assertEqual(N['can_partition'](a), sum(a) % 2 == 0 and sum(a) // 2 in sums)
            mat = [[RNG.randint(1, 9) for _ in range(RNG.randint(1, 3))] for _ in range(RNG.randint(1, 3))]
            t = RNG.randint(1, 30)
            self.assertEqual(N['minimize_the_difference'](mat, t), min(abs(sum(c) - t) for c in itertools.product(*mat)))

    def test_cpp(self):
        out = run_cpp(CH, '03_bit_library', 'canPartition', """
int main() {
    mt19937 rng(41);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 8 + 1; vector<int> a(n); for (auto& x : a) x = rng() % 9 + 1;
        int total = accumulate(a.begin(), a.end(), 0); bool want = false;
        for (int m = 0; m < (1 << n); m++) { int s = 0; for (int i = 0; i < n; i++) if (m >> i & 1) s += a[i]; if (2 * s == total) want = true; }
        if (canPartition(a) != want) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A04(unittest.TestCase):
    def test_tricks(self):
        N = ns('04_bitwise_tricks')
        for _ in range(500):
            x = RNG.randint(0, 2**32 - 1)
            self.assertEqual(N['reverse_bits'](x), int(format(x, '032b')[::-1], 2))
            n = RNG.choice([RNG.randint(-5, 2**20), 4 ** RNG.randint(0, 12), 2 ** RNG.randint(0, 25)])
            self.assertEqual(N['is_power_of_four'](n), n > 0 and any(4 ** k == n for k in range(20)))
            m = RNG.randint(0, 10**6)
            self.assertEqual(N['bitwise_complement'](m), int(''.join('1' if c == '0' else '0' for c in bin(m)[2:]), 2))
            v = RNG.randint(0, 5000)
            p = 1
            while p < v:
                p *= 2
            self.assertEqual(N['next_power_of_two'](v), p)
            a, b = RNG.randint(-1000, 1000), RNG.randint(-1000, 1000)
            self.assertEqual(N['get_sum'](a, b), a + b)
            self.assertEqual(N['xor_swap'](a, b), (b, a))
        for a, b in [(2**31 - 1, 0), (-2**31, 0), (-1, 1), (-2**31, 2**31 - 1)]:
            self.assertEqual(N['get_sum'](a, b), a + b)

    def test_cpp(self):
        out = run_cpp(CH, '04_bitwise_tricks', ('reverseBits', 'getSum'), """
int main() {
    mt19937 rng(42);
    for (int i = 0; i < 10000; i++) {
        uint32_t x = rng(); uint32_t r = 0; for (int k = 0; k < 32; k++) if (x >> k & 1) r |= 1u << (31 - k);
        int a = (int)(rng() % 20001) - 10000, b = (int)(rng() % 20001) - 10000;
        if (reverseBits(x) != r || getSum(a, b) != a + b) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A05(unittest.TestCase):
    def test_sos(self):
        N = ns('05_bit_dp')
        for _ in range(100):
            n = RNG.randint(0, 6)
            a = [RNG.randint(-5, 9) for _ in range(1 << n)]
            F = N['sum_over_subsets'](a, n)
            for m in range(1 << n):
                self.assertEqual(F[m], sum(a[s] for s in range(1 << n) if s & ~m == 0))
        for _ in range(100):
            nums = [RNG.randint(0, 31) for _ in range(RNG.randint(1, 12))]
            want = sum(1 for i, j in itertools.combinations(range(len(nums)), 2) if nums[i] & nums[j] == 0)
            self.assertEqual(N['count_and_zero_pairs'](nums, 5), want)

    def test_hats(self):
        f = ns('05_bit_dp')['number_ways']
        for _ in range(100):
            n = RNG.randint(1, 4)
            hats = [RNG.sample(range(1, 7), RNG.randint(1, 4)) for _ in range(n)]
            want = sum(1 for c in itertools.product(*hats) if len(set(c)) == n)
            self.assertEqual(f(hats), want)

    def test_gray(self):
        f = ns('05_bit_dp')['gray_code']
        for n in range(1, 10):
            g = f(n)
            self.assertEqual(sorted(g), list(range(1 << n)))
            self.assertEqual(g[0], 0)
            for a, b in zip(g, g[1:] + g[:1]):
                self.assertEqual(bin(a ^ b).count('1'), 1)

    def test_cpp(self):
        out = run_cpp(CH, '05_bit_dp', 'sumOverSubsets', """
int main() {
    mt19937 rng(43);
    for (int it = 0; it < 50; it++) {
        int n = rng() % 7; vector<long long> a(1 << n); for (auto& x : a) x = (long long)(rng() % 15) - 5;
        auto F = sumOverSubsets(a, n);
        for (int m = 0; m < (1 << n); m++) { long long s = 0; for (int t = 0; t < (1 << n); t++) if ((t & ~m) == 0) s += a[t]; if (F[m] != s) { puts("FAIL"); return 1; } }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


if __name__ == '__main__':
    unittest.main(verbosity=1)
