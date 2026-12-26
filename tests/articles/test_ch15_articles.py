"""第 15 章（其它）文章程式碼的驗證：python3 tests/articles/test_ch15_articles.py"""
import itertools
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '15'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(1515)


def ns(name):
    return _ns(CH, name)


def canon(res):
    return sorted(tuple(sorted(x)) for x in res)


class A01(unittest.TestCase):
    def test_methods(self):
        N = ns('01_subsets')
        for n in range(0, 9):
            nums = RNG.sample(range(-20, 20), n)
            want = canon(list(c) for r in range(n + 1) for c in itertools.combinations(nums, r))
            for name in ('subsets_backtrack', 'subsets_binary', 'subsets_bitmask', 'subsets_cascade',
                         'subsets_gray', 'subsets_stack', 'subsets_divide'):
                got = N[name](list(nums))
                self.assertEqual(canon(got), want, name)
                self.assertEqual(len(got), 1 << n, name)
            self.assertEqual(N['subsets_stack'](list(nums)), N['subsets_backtrack'](list(nums)))
            sums = N['all_subset_sums_gray'](nums)
            self.assertEqual(sorted(sums), sorted(sum(x) for x in want))
            self.assertEqual(sums, [sum(x) for x in N['subsets_gray'](nums)])
        self.assertEqual(N['subsets_backtrack']([1, 2, 3]), [[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]])
        for mask in range(64):
            self.assertEqual(sorted(N['submasks'](mask)), [s for s in range(64) if s & mask == s])

    def test_variants(self):
        N = ns('01_subsets')
        for _ in range(200):
            nums = [RNG.randint(0, 3) for _ in range(RNG.randint(0, 7))]
            got = N['subsets_with_dup'](nums)
            want = sorted({tuple(sorted(c)) for r in range(len(nums) + 1) for c in itertools.combinations(nums, r)})
            self.assertEqual(sorted(tuple(sorted(x)) for x in got), want)
            self.assertEqual(len(got), len(want))
            n = RNG.randint(1, 8)
            k = RNG.randint(1, n)
            self.assertEqual(N['combine'](n, k), [list(c) for c in itertools.combinations(range(1, n + 1), k)])
            nums = [RNG.randint(-30, 30) for _ in range(RNG.randint(1, 12))]
            goal = RNG.randint(-60, 60)
            want = min(abs(sum(c) - goal) for r in range(len(nums) + 1) for c in itertools.combinations(nums, r))
            self.assertEqual(N['min_abs_difference'](nums, goal), want)

    def test_benchmark_runs(self):
        N = ns('01_subsets')
        res = N['benchmark'](8, 1)
        self.assertEqual(len(res), 7)

    def test_cpp(self):
        out = run_cpp(CH, '01_subsets', ('subsets(', 'subsetsBitmask'), """
int main() {
    vector<int> a = {1, 2, 3};
    auto r = subsets(a);
    for (auto &s : r) { cout << '['; for (int x : s) cout << x; cout << ']'; }
    cout << ' ' << subsetsBitmask(a).size() << endl;
}
""")
        self.assertEqual(out.split(), ['[][1][12][123][13][2][23][3]', '8'])


if __name__ == '__main__':
    unittest.main(verbosity=1)
