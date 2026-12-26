"""第 11 章（進階資料結構）文章程式碼的驗證：python3 tests/articles/test_ch11_articles.py"""
import bisect
import heapq
import itertools
import math
import os
import sys
import unittest
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '11'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(1111)


def ns(name):
    return _ns(CH, name)


def rl(lo=-5, hi=9, nmin=1, nmax=9):
    return [RNG.randint(lo, hi) for _ in range(RNG.randint(nmin, nmax))]


def spans(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n + 1)]


class A01(unittest.TestCase):
    def test_prefix_queries(self):
        N = ns('01_prefix_sum')
        for _ in range(300):
            a = rl()
            na = N['NumArray'](a)
            for l, r in [tuple(sorted(RNG.sample(range(len(a)), 2))) if len(a) > 1 else (0, 0) for _ in range(5)]:
                self.assertEqual(na.sum_range(l, r), sum(a[l:r + 1]))

    def test_counting(self):
        N = ns('01_prefix_sum')
        for _ in range(400):
            a = rl(-4, 4)
            k = RNG.randint(-5, 5)
            self.assertEqual(N['subarray_sum'](a, k), sum(sum(a[i:j]) == k for i, j in spans(len(a))))
            m = RNG.randint(1, 6)
            self.assertEqual(N['subarrays_div_by_k'](a, m), sum(sum(a[i:j]) % m == 0 for i, j in spans(len(a))))
            b = rl(0, 9)
            self.assertEqual(N['check_subarray_sum'](b, m), any(sum(b[i:j]) % m == 0 for i, j in spans(len(b)) if j - i >= 2), (b, m))
            c = [RNG.randint(0, 1) for _ in range(RNG.randint(1, 10))]
            self.assertEqual(N['find_max_length'](c), max([j - i for i, j in spans(len(c)) if c[i:j].count(0) == c[i:j].count(1)], default=0))

    def test_difference(self):
        N = ns('01_prefix_sum')
        for _ in range(300):
            n = RNG.randint(1, 8)
            ups = [tuple(sorted(RNG.sample(range(n), 2))) + (RNG.randint(-3, 3),) if n > 1 else (0, 0, 1) for _ in range(RNG.randint(1, 4))]
            want = [0] * n
            for l, r, v in ups:
                for i in range(l, r + 1):
                    want[i] += v
            self.assertEqual(N['apply_range_adds'](n, ups), want)
            books = [[l + 1, r + 1, abs(v) + 1] for l, r, v in ups]
            want2 = [0] * n
            for f, l, s in books:
                for i in range(f - 1, l):
                    want2[i] += s
            self.assertEqual(N['corp_flight_bookings'](books, n), want2)
            trips = [[RNG.randint(1, 4), *sorted(RNG.sample(range(0, 8), 2))] for _ in range(RNG.randint(1, 4))]
            cap = RNG.randint(1, 8)
            ok = all(sum(p for p, s, e in trips if s <= t < e) <= cap for t in range(0, 9))
            self.assertEqual(N['car_pooling'](trips, cap), ok, (trips, cap))

    def test_cpp(self):
        out = run_cpp(CH, '01_prefix_sum', 'class NumArray', """
int main() {
    vector<int> a = {3, -1, 4, 1, -5, 9};
    NumArray na(a);
    bool ok = true;
    for (int l = 0; l < 6; l++) for (int r = l; r < 6; r++) { long long s = 0; for (int i = l; i <= r; i++) s += a[i]; ok &= na.sumRange(l, r) == s; }
    puts(ok ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A02(unittest.TestCase):
    def rand_mat(self, lo=-5, hi=9):
        R, C = RNG.randint(1, 4), RNG.randint(1, 4)
        return [[RNG.randint(lo, hi) for _ in range(C)] for _ in range(R)]

    def rects(self, R, C):
        for r1 in range(R):
            for r2 in range(r1, R):
                for c1 in range(C):
                    for c2 in range(c1, C):
                        yield r1, c1, r2, c2

    def test_region_and_block(self):
        N = ns('02_prefix_sum_2d')
        for _ in range(200):
            m = self.rand_mat()
            R, C = len(m), len(m[0])
            nm = N['NumMatrix'](m)
            for r1, c1, r2, c2 in self.rects(R, C):
                self.assertEqual(nm.sum_region(r1, c1, r2, c2), sum(m[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)))
            k = RNG.randint(0, 2)
            want = [[sum(m[i][j] for i in range(R) for j in range(C) if abs(i - r) <= k and abs(j - c) <= k) for c in range(C)] for r in range(R)]
            self.assertEqual(N['matrix_block_sum'](m, k), want)

    def test_diff_2d(self):
        f = ns('02_prefix_sum_2d')['range_add_queries']
        for _ in range(200):
            n = RNG.randint(1, 5)
            qs = []
            for _ in range(RNG.randint(1, 4)):
                r1, r2 = sorted((RNG.randrange(n), RNG.randrange(n)))
                c1, c2 = sorted((RNG.randrange(n), RNG.randrange(n)))
                qs.append([r1, c1, r2, c2])
            want = [[sum(1 for a, b, c, d in qs if a <= r <= c and b <= col <= d) for col in range(n)] for r in range(n)]
            self.assertEqual(f(n, qs), want)

    def test_submatrix(self):
        N = ns('02_prefix_sum_2d')
        for _ in range(200):
            m = self.rand_mat(-3, 3)
            R, C = len(m), len(m[0])
            sums = [sum(m[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)) for r1, c1, r2, c2 in self.rects(R, C)]
            t = RNG.randint(-3, 3)
            self.assertEqual(N['num_submatrix_sum_target'](m, t), sums.count(t))
            k = RNG.randint(-3, 6)
            cand = [s for s in sums if s <= k]
            if cand:
                self.assertEqual(N['max_sum_submatrix'](m, k), max(cand), (m, k))

    def test_cpp(self):
        out = run_cpp(CH, '02_prefix_sum_2d', 'class NumMatrix', """
int main() {
    vector<vector<int>> m = {{3, 0, 1, 4}, {5, -6, 3, 2}, {1, 2, 0, 1}};
    NumMatrix nm(m); bool ok = true;
    for (int a = 0; a < 3; a++) for (int c = a; c < 3; c++) for (int b = 0; b < 4; b++) for (int d = b; d < 4; d++) {
        long long s = 0; for (int i = a; i <= c; i++) for (int j = b; j <= d; j++) s += m[i][j]; ok &= nm.sumRegion(a, b, c, d) == s; }
    puts(ok ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A03(unittest.TestCase):
    def test_min_heap(self):
        H = ns('03_heap_intro')['MinHeap']
        for _ in range(300):
            h, ref = H(), []
            for _ in range(30):
                if RNG.random() < 0.6 or not ref:
                    x = RNG.randint(-9, 9)
                    h.push(x)
                    heapq.heappush(ref, x)
                else:
                    self.assertEqual(h.pop(), heapq.heappop(ref))
                self.assertEqual(len(h), len(ref))

    def test_problems(self):
        N = ns('03_heap_intro')
        for _ in range(300):
            st = rl(1, 9, 1, 8)
            s = sorted(st)
            while len(s) > 1:
                a, b = s.pop(), s.pop()
                if a != b:
                    bisect.insort(s, a - b)
            self.assertEqual(N['last_stone_weight'](st), s[0] if s else 0)
            meetings = [sorted(RNG.sample(range(0, 20), 2)) for _ in range(RNG.randint(1, 8))]
            want = max(sum(1 for a, b in meetings if a <= t < b) for t in range(20))
            self.assertEqual(N['min_meeting_rooms'](meetings), want, meetings)
            pts = [[RNG.randint(-5, 5), RNG.randint(-5, 5)] for _ in range(RNG.randint(1, 8))]
            k = RNG.randint(1, len(pts))
            got = N['k_closest'](pts, k)
            d = sorted(x * x + y * y for x, y in pts)
            self.assertEqual(sorted(x * x + y * y for x, y in got), d[:k])

    def test_merge_k(self):
        N = ns('03_heap_intro')
        for _ in range(300):
            lists = [sorted(rl(0, 9, 0, 5)) for _ in range(RNG.randint(0, 5))]
            heads = []
            for vals in lists:
                head = None
                for v in reversed(vals):
                    head = N['ListNode'](v, head)
                heads.append(head)
            out, node = [], N['merge_k_lists'](heads)
            while node:
                out.append(node.val)
                node = node.next
            self.assertEqual(out, sorted(v for l in lists for v in l))

    def test_cpp(self):
        out = run_cpp(CH, '03_heap_intro', 'minMeetingRooms', """
int main() {
    mt19937 rng(24);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 8 + 1; vector<vector<int>> v(n);
        for (auto& x : v) { int a = rng() % 20, b = rng() % 20; if (a == b) b++; x = {min(a, b), max(a, b)}; }
        int best = 0; for (int t = 0; t < 21; t++) { int c = 0; for (auto& x : v) c += x[0] <= t && t < x[1]; best = max(best, c); }
        if (minMeetingRooms(v) != best) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A04(unittest.TestCase):
    def comps(self, nodes, edges):
        parent = {x: x for x in nodes}

        def f(x):
            while parent[x] != x:
                x = parent[x]
            return x
        for a, b in edges:
            parent[f(a)] = f(b)
        groups = {}
        for x in nodes:
            groups.setdefault(f(x), []).append(x)
        return list(groups.values())

    def test_modeling(self):
        N = ns('04_union_find')
        for _ in range(300):
            a = rl(-5, 15, 0, 10)
            s, best = set(a), 0
            for x in s:
                y = x
                while y in s:
                    y += 1
                best = max(best, y - x)
            self.assertEqual(N['longest_consecutive'](a), best)
            stones = list({(RNG.randint(0, 4), RNG.randint(0, 4)) for _ in range(RNG.randint(1, 8))})
            edges = [(i, j) for i in range(len(stones)) for j in range(i) if stones[i][0] == stones[j][0] or stones[i][1] == stones[j][1]]
            self.assertEqual(N['remove_stones']([list(x) for x in stones]), len(stones) - len(self.comps(range(len(stones)), edges)))

    def test_equations_and_swaps(self):
        N = ns('04_union_find')
        for _ in range(300):
            eqs = [RNG.choice('abcd') + RNG.choice(['==', '!=']) + RNG.choice('abcd') for _ in range(RNG.randint(1, 6))]
            ok = any(all((assign[e[0]] == assign[e[3]]) == (e[1] == '=') for e in eqs)
                     for assign in (dict(zip('abcd', p)) for p in itertools.product(range(4), repeat=4)))
            self.assertEqual(N['equations_possible'](eqs), ok, eqs)
            s = ''.join(RNG.choice('dcba') for _ in range(RNG.randint(1, 7)))
            pairs = [sorted(RNG.sample(range(len(s)), 2)) for _ in range(RNG.randint(0, 3))] if len(s) > 1 else []
            # 參考：BFS 走過所有能交換出的字串
            seen, stack = {s}, [s]
            while stack:
                t = stack.pop()
                for a, b in pairs:
                    u = list(t)
                    u[a], u[b] = u[b], u[a]
                    u = ''.join(u)
                    if u not in seen:
                        seen.add(u)
                        stack.append(u)
            self.assertEqual(N['smallest_string_with_swaps'](s, pairs), min(seen), (s, pairs))

    def test_division(self):
        f = ns('04_union_find')['calc_equation']
        for _ in range(300):
            names = 'abcde'
            val = {c: Fraction(RNG.randint(1, 9)) for c in names}
            eqs = [RNG.sample(names, 2) for _ in range(RNG.randint(1, 5))]
            vals = [float(val[a] / val[b]) for a, b in eqs]
            qs = [[RNG.choice(names + 'x'), RNG.choice(names + 'x')] for _ in range(6)]
            comps = self.comps(set(c for e in eqs for c in e), eqs)
            got = f(eqs, vals, qs)
            for (x, y), g in zip(qs, got):
                same = any(x in c and y in c for c in comps)
                if same:
                    self.assertAlmostEqual(g, float(val[x] / val[y]), places=9)
                else:
                    self.assertEqual(g, -1.0)

    def test_last_day(self):
        from collections import deque
        f = ns('04_union_find')['latest_day_to_cross']
        for _ in range(200):
            R, C = RNG.randint(2, 4), RNG.randint(1, 4)
            cells = [[r + 1, c + 1] for r in range(R) for c in range(C)]
            RNG.shuffle(cells)

            def can(day):
                water = {(r - 1, c - 1) for r, c in cells[:day]}
                q = deque((0, c) for c in range(C) if (0, c) not in water)
                seen = set(q)
                while q:
                    r, c = q.popleft()
                    if r == R - 1:
                        return True
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in water and (nr, nc) not in seen:
                            seen.add((nr, nc))
                            q.append((nr, nc))
                return False
            want = max([d for d in range(len(cells) + 1) if can(d)], default=0)
            self.assertEqual(f(R, C, cells), want, (R, C, cells))


class A05(unittest.TestCase):
    def test_trie(self):
        N = ns('05_trie')
        for _ in range(200):
            words = [''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 4))) for _ in range(RNG.randint(1, 8))]
            t, wd = N['Trie'](), N['WordDictionary']()
            for w in words:
                t.insert(w)
                wd.add_word(w)
            for _ in range(10):
                q = ''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 4)))
                self.assertEqual(t.search(q), q in words)
                self.assertEqual(t.starts_with(q), any(w.startswith(q) for w in words))
                pat = ''.join(RNG.choice('ab.') for _ in range(RNG.randint(1, 4)))
                self.assertEqual(wd.search(pat), any(len(w) == len(pat) and all(p in ('.', c) for p, c in zip(pat, w)) for w in words))

    def test_longest_word_and_suggest(self):
        N = ns('05_trie')
        for _ in range(300):
            words = list({''.join(RNG.choice('ab') for _ in range(RNG.randint(1, 4))) for _ in range(RNG.randint(1, 10))})
            ok = [w for w in words if all(w[:i] in words for i in range(1, len(w)))]
            want = min(ok, key=lambda w: (-len(w), w)) if ok else ''
            self.assertEqual(N['longest_word'](words), want, words)
            prods = list({''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 4))) for _ in range(RNG.randint(1, 8))})
            sw = ''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 4)))
            want = [sorted(p for p in prods if p.startswith(sw[:i]))[:3] for i in range(1, len(sw) + 1)]
            self.assertEqual(N['suggested_products'](prods, sw), want)

    def test_max_xor(self):
        f = ns('05_trie')['find_maximum_xor']
        for _ in range(300):
            a = [RNG.randint(0, 2**31 - 1) if RNG.random() < 0.3 else RNG.randint(0, 64) for _ in range(RNG.randint(1, 8))]
            self.assertEqual(f(a), max(x ^ y for x in a for y in a))

    def test_cpp(self):
        out = run_cpp(CH, '05_trie', 'struct Trie', """
int main() {
    mt19937 rng(25);
    for (int it = 0; it < 300; it++) {
        Trie t; set<string> ws; int n = rng() % 8 + 1;
        for (int i = 0; i < n; i++) { string w; int L = rng() % 4 + 1; for (int j = 0; j < L; j++) w += char('a' + rng() % 3); t.insert(w); ws.insert(w); }
        for (int q = 0; q < 10; q++) {
            string s; int L = rng() % 4 + 1; for (int j = 0; j < L; j++) s += char('a' + rng() % 3);
            bool pre = false; for (auto& w : ws) if (w.compare(0, s.size(), s) == 0) pre = true;
            if (t.search(s) != (bool)ws.count(s) || t.startsWith(s) != pre) { puts("FAIL"); return 1; }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A06(unittest.TestCase):
    def test_bit_and_mutable(self):
        N = ns('06_fenwick_tree_and_segment_tree')
        for _ in range(200):
            a = rl()
            na = N['NumArrayMutable'](a)
            cur = a[:]
            for _ in range(20):
                if RNG.random() < 0.5:
                    i, v = RNG.randrange(len(a)), RNG.randint(-9, 9)
                    na.update(i, v)
                    cur[i] = v
                else:
                    l, r = sorted((RNG.randrange(len(a)), RNG.randrange(len(a))))
                    self.assertEqual(na.sum_range(l, r), sum(cur[l:r + 1]))

    def test_counting(self):
        N = ns('06_fenwick_tree_and_segment_tree')
        for _ in range(400):
            a = rl(-6, 6, 1, 10)
            n = len(a)
            self.assertEqual(N['count_smaller'](a), [sum(a[j] < a[i] for j in range(i + 1, n)) for i in range(n)])
            self.assertEqual(N['reverse_pairs'](a), sum(a[i] > 2 * a[j] for i in range(n) for j in range(i + 1, n)), a)

    def test_segment_tree(self):
        S = ns('06_fenwick_tree_and_segment_tree')['SegmentTree']
        for _ in range(200):
            a = rl()
            for op, e in ((min, math.inf), (max, -math.inf), (lambda x, y: x + y, 0), (math.gcd, 0)):
                st, cur = S(a, op, e), a[:]
                for _ in range(15):
                    if RNG.random() < 0.4:
                        i, v = RNG.randrange(len(a)), RNG.randint(-9, 9)
                        st.update(i, v)
                        cur[i] = v
                    l, r = sorted((RNG.randrange(len(a)), RNG.randrange(len(a))))
                    want = e
                    for x in cur[l:r + 1]:
                        want = op(want, x)
                    self.assertEqual(st.query(l, r), want)
            # 不可交換的運算：字串串接
            words = [chr(97 + i) for i in range(len(a))]
            st = S(words, lambda x, y: x + y, '')
            for _ in range(10):
                l, r = sorted((RNG.randrange(len(a)), RNG.randrange(len(a))))
                self.assertEqual(st.query(l, r), ''.join(words[l:r + 1]))

    def test_cpp(self):
        out = run_cpp(CH, '06_fenwick_tree_and_segment_tree', ('struct BIT', 'struct SegTree'), """
int main() {
    mt19937 rng(26);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 10 + 1; vector<int> a(n); for (auto& x : a) x = (int)(rng() % 19) - 9;
        BIT b(n); for (int i = 0; i < n; i++) b.add(i + 1, a[i]);
        SegTree s(a);
        for (int q = 0; q < 20; q++) {
            int i = rng() % n, v = (int)(rng() % 19) - 9;
            b.add(i + 1, v - a[i]); a[i] = v; s.update(i, v);
            int l = rng() % n, r = rng() % n; if (l > r) swap(l, r);
            long long sum = 0; int mn = INT_MAX; for (int k = l; k <= r; k++) { sum += a[k]; mn = min(mn, a[k]); }
            if (b.rangeSum(l + 1, r + 1) != sum || s.query(l, r) != mn) { puts("FAIL"); return 1; }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A07(unittest.TestCase):
    def test_lazy(self):
        L = ns('07_segment_tree')['LazySegTree']
        for _ in range(200):
            a = rl()
            t, cur = L(a), a[:]
            for _ in range(25):
                l, r = sorted((RNG.randrange(len(a)), RNG.randrange(len(a))))
                if RNG.random() < 0.5:
                    v = RNG.randint(-5, 5)
                    t.add(l, r, v)
                    for i in range(l, r + 1):
                        cur[i] += v
                else:
                    self.assertEqual(t.query(l, r), sum(cur[l:r + 1]))

    def test_falling_squares(self):
        f = ns('07_segment_tree')['falling_squares']
        for _ in range(300):
            pos = [[RNG.randint(1, 10), RNG.randint(1, 4)] for _ in range(RNG.randint(1, 7))]
            heights = {}
            out, best = [], 0
            for left, side in pos:
                cells = range(left, left + side)
                base = max(heights.get(x, 0) for x in cells)
                for x in cells:
                    heights[x] = base + side
                best = max(best, base + side)
                out.append(best)
            self.assertEqual(f(pos), out, pos)

    def test_calendar(self):
        C = ns('07_segment_tree')['MyCalendarThree']
        for _ in range(100):
            cal, booked = C(), []
            for _ in range(10):
                s = RNG.randint(0, 30)
                e = s + RNG.randint(1, 10)
                booked.append((s, e))
                pts = {x for a, b in booked for x in (a, b)}
                want = max(sum(1 for a, b in booked if a <= t < b) for t in pts)
                self.assertEqual(cal.book(s, e), want)
        cal = C()
        self.assertEqual(cal.book(10**9 - 5, 10**9), 1)
        self.assertEqual(cal.book(0, 10**9), 2)

    def test_cpp(self):
        out = run_cpp(CH, '07_segment_tree', 'struct LazySeg', """
int main() {
    mt19937 rng(27);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 10 + 1; LazySeg t(n); vector<long long> a(n, 0);
        for (int q = 0; q < 30; q++) {
            int l = rng() % n, r = rng() % n; if (l > r) swap(l, r);
            if (rng() % 2) { int v = (int)(rng() % 11) - 5; t.add(l, r, v); for (int i = l; i <= r; i++) a[i] += v; }
            else { long long s = 0; for (int i = l; i <= r; i++) s += a[i]; if (t.query(l, r) != s) { puts("FAIL"); return 1; } }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A08(unittest.TestCase):
    def test_li_chao(self):
        T = ns('08_li_chao_segment_tree')['LiChaoTree']
        for _ in range(200):
            lo = RNG.randint(-20, 0)
            hi = lo + RNG.randint(0, 40)
            t, lines = T(lo, hi), []
            for _ in range(15):
                if RNG.random() < 0.5 or not lines:
                    k, b = RNG.randint(-5, 5), RNG.randint(-20, 20)
                    t.add(k, b)
                    lines.append((k, b))
                else:
                    x = RNG.randint(lo, hi)
                    self.assertEqual(t.query(x), max(k * x + b for k, b in lines))

    def test_frog(self):
        f = ns('08_li_chao_segment_tree')['frog_min_cost']
        for _ in range(200):
            h = sorted(RNG.sample(range(1, 40), RNG.randint(2, 8)))
            C = RNG.randint(0, 30)
            dp = [0] + [math.inf] * (len(h) - 1)
            for i in range(1, len(h)):
                dp[i] = min(dp[j] + (h[i] - h[j]) ** 2 + C for j in range(i))
            self.assertEqual(f(h, C), dp[-1], (h, C))

    def test_cpp(self):
        out = run_cpp(CH, '08_li_chao_segment_tree', 'struct LiChao', """
int main() {
    mt19937 rng(28);
    for (int it = 0; it < 300; it++) {
        long long lo = -(long long)(rng() % 20), hi = lo + rng() % 40; LiChao t(lo, hi); vector<pair<long long,long long>> ls;
        for (int q = 0; q < 15; q++) {
            if (ls.empty() || rng() % 2) { long long k = (long long)(rng() % 11) - 5, b = (long long)(rng() % 41) - 20; t.add(k, b); ls.push_back({k, b}); }
            else { long long x = lo + rng() % (hi - lo + 1), w = LLONG_MIN; for (auto& [k, b] : ls) w = max(w, k * x + b); if (t.query(x) != w) { puts("FAIL"); return 1; } }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


if __name__ == '__main__':
    unittest.main(verbosity=1)
