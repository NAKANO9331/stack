"""第 3 章（滑動視窗與雙指標）文章程式碼的驗證：python3 tests/articles/test_ch03_articles.py"""
import itertools
import os
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '03'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(303)


def ns(name):
    return _ns(CH, name)


def rl(lo=-5, hi=9, nmin=1, nmax=9):
    return [RNG.randint(lo, hi) for _ in range(RNG.randint(nmin, nmax))]


def subarrays(a):
    return [(i, j) for i in range(len(a)) for j in range(i + 1, len(a) + 1)]


class A00(unittest.TestCase):
    def test_both_max_sum(self):
        N = ns('00_introduction')
        for _ in range(300):
            a = rl()
            k = RNG.randint(1, len(a))
            want = max(sum(a[i:i + k]) for i in range(len(a) - k + 1))
            self.assertEqual(N['max_sum_brute'](a, k), want)
            self.assertEqual(N['max_sum_window'](a, k), want, (a, k))


class A01(unittest.TestCase):
    def test_template_and_average(self):
        N = ns('01_fixed_length_window')
        for _ in range(300):
            a = rl()
            k = RNG.randint(1, len(a))
            sums = [sum(a[i:i + k]) for i in range(len(a) - k + 1)]
            self.assertEqual(N['fixed_window_template'](a, k), sums)
            self.assertAlmostEqual(N['find_max_average'](a, k), max(sums) / k)

    def test_vowels(self):
        f = ns('01_fixed_length_window')['max_vowels']
        for _ in range(300):
            s = ''.join(RNG.choice('abeiou') for _ in range(RNG.randint(1, 12)))
            k = RNG.randint(1, len(s))
            self.assertEqual(f(s, k), max(sum(c in 'aeiou' for c in s[i:i + k]) for i in range(len(s) - k + 1)))

    def test_anagrams(self):
        f = ns('01_fixed_length_window')['find_anagrams']
        for _ in range(400):
            s = ''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 12)))
            p = ''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 4)))
            want = [i for i in range(len(s) - len(p) + 1) if sorted(s[i:i + len(p)]) == sorted(p)]
            self.assertEqual(f(s, p), want, (s, p))

    def test_cards(self):
        f = ns('01_fixed_length_window')['max_score']
        for _ in range(400):
            a = rl(1, 9)
            k = RNG.randint(1, len(a))
            want = max(sum(a[:i]) + sum(a[len(a) - (k - i):]) for i in range(k + 1))
            self.assertEqual(f(a, k), want, (a, k))

    def test_sliding_max(self):
        f = ns('01_fixed_length_window')['max_sliding_window']
        for _ in range(400):
            a = rl()
            k = RNG.randint(1, len(a))
            self.assertEqual(f(a, k), [max(a[i:i + k]) for i in range(len(a) - k + 1)], (a, k))

    def test_cpp(self):
        out = run_cpp(CH, '01_fixed_length_window', ('maxSlidingWindow', 'windowSums'), """
int main() {
    mt19937 rng(1);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 9 + 1, k = rng() % n + 1;
        vector<int> a(n); for (auto& x : a) x = (int)(rng() % 15) - 5;
        auto mx = maxSlidingWindow(a, k); auto sm = windowSums(a, k);
        for (int i = 0; i + k <= n; i++) {
            int m = *max_element(a.begin() + i, a.begin() + i + k);
            long long s = accumulate(a.begin() + i, a.begin() + i + k, 0LL);
            if (mx[i] != m || sm[i] != s) { puts("FAIL"); return 1; }
        }
        if ((int)mx.size() != n - k + 1) { puts("FAIL size"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A02(unittest.TestCase):
    def test_longest_substring(self):
        f = ns('02_variable_length_window')['length_of_longest_substring']
        for _ in range(400):
            s = ''.join(RNG.choice('abcd') for _ in range(RNG.randint(0, 12)))
            want = max([j - i for i, j in subarrays(s) if len(set(s[i:j])) == j - i], default=0)
            self.assertEqual(f(s), want, s)

    def test_fruit_and_ones(self):
        N = ns('02_variable_length_window')
        for _ in range(400):
            a = rl(0, 3)
            self.assertEqual(N['total_fruit'](a), max(j - i for i, j in subarrays(a) if len(set(a[i:j])) <= 2), a)
            b = [RNG.randint(0, 1) for _ in range(RNG.randint(1, 12))]
            k = RNG.randint(0, 3)
            self.assertEqual(N['longest_ones'](b, k), max([j - i for i, j in subarrays(b) if b[i:j].count(0) <= k], default=0), (b, k))

    def test_min_sub_array_len(self):
        f = ns('02_variable_length_window')['min_sub_array_len']
        for _ in range(400):
            a = rl(1, 6)
            t = RNG.randint(1, 25)
            self.assertEqual(f(t, a), min([j - i for i, j in subarrays(a) if sum(a[i:j]) >= t], default=0), (a, t))

    def test_min_window(self):
        f = ns('02_variable_length_window')['min_window']
        for _ in range(400):
            s = ''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 10)))
            t = ''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 4)))
            need = Counter(t)
            ok = [(j - i, i) for i, j in subarrays(s) if not (need - Counter(s[i:j]))]
            got = f(s, t)
            if not ok:
                self.assertEqual(got, '', (s, t))
            else:
                self.assertEqual(len(got), min(ok)[0], (s, t, got))
                self.assertFalse(need - Counter(got))
                self.assertIn(got, s)

    def test_product_and_k_distinct(self):
        N = ns('02_variable_length_window')
        for _ in range(400):
            a = rl(1, 6)
            k = RNG.randint(0, 40)
            want = 0
            for i, j in subarrays(a):
                p = 1
                for x in a[i:j]:
                    p *= x
                want += p < k
            self.assertEqual(N['num_subarray_product_less_than_k'](a, k), want, (a, k))
            b = rl(1, 4)
            kk = RNG.randint(1, 4)
            self.assertEqual(N['subarrays_with_k_distinct'](b, kk), sum(len(set(b[i:j])) == kk for i, j in subarrays(b)), (b, kk))

    def test_cpp(self):
        out = run_cpp(CH, '02_variable_length_window', 'lengthOfLongestSubstring', """
int main() {
    mt19937 rng(2);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 12; string s; for (int i = 0; i < n; i++) s += char('a' + rng() % 4);
        int want = 0;
        for (int i = 0; i < n; i++) for (int j = i + 1; j <= n; j++) {
            set<char> st(s.begin() + i, s.begin() + j); if ((int)st.size() == j - i) want = max(want, j - i);
        }
        if (lengthOfLongestSubstring(s) != want) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A03(unittest.TestCase):
    def test_two_sum(self):
        f = ns('03_opposite_two_pointers')['two_sum_sorted']
        for _ in range(400):
            a = sorted(rl(-5, 15, 2, 9))
            i, j = sorted(RNG.sample(range(len(a)), 2))
            t = a[i] + a[j]
            got = f(a, t)
            self.assertEqual(len(got), 2)
            self.assertTrue(got[0] < got[1] and a[got[0] - 1] + a[got[1] - 1] == t, (a, t, got))
        self.assertEqual(f([1, 2, 4], 100), [])

    def test_three_sum(self):
        f = ns('03_opposite_two_pointers')['three_sum']
        for _ in range(400):
            a = rl(-4, 4, 0, 9)
            want = sorted({tuple(sorted(c)) for c in itertools.combinations(a, 3) if sum(c) == 0})
            got = [tuple(x) for x in f(a)]
            self.assertEqual(len(got), len(set(got)), (a, got))
            self.assertEqual(sorted(tuple(sorted(x)) for x in got), want, a)

    def test_area_trap_squares(self):
        N = ns('03_opposite_two_pointers')
        for _ in range(400):
            h = rl(0, 8, 2, 10)
            self.assertEqual(N['max_area'](h), max(min(h[i], h[j]) * (j - i) for i, j in itertools.combinations(range(len(h)), 2)))
            want = sum(max(0, min(max(h[:i + 1]), max(h[i:])) - h[i]) for i in range(len(h)))
            self.assertEqual(N['trap'](h), want, h)
            a = sorted(rl(-9, 9))
            self.assertEqual(N['sorted_squares'](a), sorted(x * x for x in a))
        self.assertEqual(N['trap']([]), 0)

    def test_palindromes(self):
        N = ns('03_opposite_two_pointers')
        for _ in range(500):
            s = ''.join(RNG.choice('aAb, 1') for _ in range(RNG.randint(0, 10)))
            clean = [c.lower() for c in s if c.isalnum()]
            self.assertEqual(N['is_palindrome'](s), clean == clean[::-1], s)
            t = ''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 9)))
            want = t == t[::-1] or any((t[:i] + t[i + 1:]) == (t[:i] + t[i + 1:])[::-1] for i in range(len(t)))
            self.assertEqual(N['valid_palindrome'](t), want, t)

    def test_cpp(self):
        out = run_cpp(CH, '03_opposite_two_pointers', 'twoSumSorted', """
int main() {
    mt19937 rng(3);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 8 + 2; vector<int> a(n); for (auto& x : a) x = rng() % 20; sort(a.begin(), a.end());
        int t = rng() % 40; bool ex = false;
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (a[i] + a[j] == t) ex = true;
        auto r = twoSumSorted(a, t);
        if (ex != !r.empty()) { puts("FAIL"); return 1; }
        if (!r.empty() && (r[0] >= r[1] || a[r[0] - 1] + a[r[1] - 1] != t)) { puts("FAIL2"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A04(unittest.TestCase):
    def test_removals(self):
        N = ns('04_same_direction_two_pointers')
        for _ in range(500):
            a = sorted(rl(0, 4, 0, 10))
            b = a[:]
            k = N['remove_duplicates'](b)
            self.assertEqual(b[:k], sorted(set(a)))
            c = a[:]
            k = N['remove_duplicates_at_most_two'](c)
            want = []
            for x in a:
                if want.count(x) < 2:
                    want.append(x)
            self.assertEqual(c[:k], want, a)
            d = rl(0, 3, 0, 10)
            v = RNG.randint(0, 3)
            e = d[:]
            k = N['remove_element'](e, v)
            self.assertEqual(e[:k], [x for x in d if x != v])
            z = d[:]
            N['move_zeroes'](z)
            self.assertEqual(z, [x for x in d if x != 0] + [0] * d.count(0))

    def test_merge_and_subsequence(self):
        N = ns('04_same_direction_two_pointers')
        for _ in range(500):
            a, b = sorted(rl(0, 9, 0, 6)), sorted(rl(0, 9, 0, 6))
            x = a + [0] * len(b)
            N['merge'](x, len(a), b, len(b))
            self.assertEqual(x, sorted(a + b))
            s = ''.join(RNG.choice('ab') for _ in range(RNG.randint(0, 4)))
            t = ''.join(RNG.choice('ab') for _ in range(RNG.randint(0, 7)))
            want = any(''.join(c) == s for r in range(len(t) + 1) for c in itertools.combinations(t, r))
            self.assertEqual(N['is_subsequence'](s, t), want, (s, t))

    def build(self, vals, pos=-1):
        L = ns('04_same_direction_two_pointers')['ListNode']
        nodes = [L(v) for v in vals]
        for a, b in zip(nodes, nodes[1:]):
            a.next = b
        if pos >= 0 and nodes:
            nodes[-1].next = nodes[pos]
        return (nodes[0] if nodes else None), nodes

    def test_linked_lists(self):
        N = ns('04_same_direction_two_pointers')
        for _ in range(400):
            n = RNG.randint(1, 9)
            head, nodes = self.build(list(range(n)))
            self.assertIs(N['middle_node'](head), nodes[n // 2])
            pos = RNG.choice([-1] + list(range(n)))
            head, nodes = self.build(list(range(n)), pos)
            self.assertEqual(N['has_cycle'](head), pos >= 0)
            self.assertIs(N['detect_cycle'](head), nodes[pos] if pos >= 0 else None)
            head, _ = self.build(list(range(n)))
            k = RNG.randint(1, n)
            out = N['remove_nth_from_end'](head, k)
            vals = []
            while out:
                vals.append(out.val)
                out = out.next
            want = list(range(n))
            del want[n - k]
            self.assertEqual(vals, want, (n, k))

    def test_cpp(self):
        out = run_cpp(CH, '04_same_direction_two_pointers', 'int removeDuplicates', """
int main() {
    mt19937 rng(4);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 10; vector<int> a(n); for (auto& x : a) x = rng() % 4; sort(a.begin(), a.end());
        auto b = a; int k = removeDuplicates(b);
        set<int> s(a.begin(), a.end());
        if (k != (int)s.size() || !equal(s.begin(), s.end(), b.begin())) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


if __name__ == '__main__':
    unittest.main(verbosity=1)
