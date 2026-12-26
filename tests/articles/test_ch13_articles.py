"""第 13 章（貪心）文章程式碼的驗證：python3 tests/articles/test_ch13_articles.py"""
import heapq
import itertools
import os
import sys
import unittest
from collections import Counter, deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '13'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(1313)


def ns(name):
    return _ns(CH, name)


def rand_intervals(k, T=20, maxlen=6):
    out = []
    for _ in range(k):
        s = RNG.randint(0, T)
        out.append([s, s + RNG.randint(1, maxlen)])
    return out


def max_disjoint(iv, closed=False):
    for k in range(len(iv), 0, -1):
        for c in itertools.combinations(iv, k):
            ok = all((x[1] < y[0] or y[1] < x[0]) if closed else (x[1] <= y[0] or y[1] <= x[0])
                     for x, y in itertools.combinations(c, 2))
            if ok:
                return k
    return 0


class A00(unittest.TestCase):
    def test_change(self):
        N = ns('00_introduction')
        self.assertEqual(N['greedy_change']([1, 5, 10, 50], 68), 6)
        self.assertEqual(N['greedy_change']([1, 3, 4], 6), 3)
        self.assertEqual(N['dp_change']([1, 3, 4], 6), 2)
        for _ in range(200):
            coins = RNG.sample(range(1, 12), RNG.randint(1, 4))
            amt = RNG.randint(0, 40)
            # 暴力 BFS
            dist = {0: 0}
            q = deque([0])
            while q:
                x = q.popleft()
                for c in coins:
                    if x + c <= amt and x + c not in dist:
                        dist[x + c] = dist[x] + 1
                        q.append(x + c)
            want = dist.get(amt, -1)
            self.assertEqual(N['dp_change'](coins, amt), want)
            g = N['greedy_change'](coins, amt)
            self.assertTrue(g == -1 or g >= want)
        # 文章表格中的反例
        self.assertEqual(max_disjoint([[0, 10], [1, 2], [3, 4]]), 2)
        self.assertEqual(max_disjoint([[0, 5], [4, 6], [5, 10]]), 2)


class A01(unittest.TestCase):
    def test_schedule(self):
        N = ns('01_interval_problems')
        for _ in range(200):
            iv = rand_intervals(RNG.randint(0, 8))
            self.assertEqual(N['max_non_overlapping'](iv), max_disjoint(iv))
            self.assertEqual(N['erase_overlap_intervals'](iv), len(iv) - max_disjoint(iv))
            if iv:
                # 452：最少箭數 = 最多兩兩不相交（閉區間）的數量
                self.assertEqual(N['find_min_arrow_shots']([list(x) for x in iv]), max_disjoint(iv, closed=True))

    def test_cover(self):
        N = ns('01_interval_problems')
        for _ in range(300):
            T = RNG.randint(1, 12)
            clips = rand_intervals(RNG.randint(1, 7), T=T, maxlen=5)
            clips = [[s, min(e, 15)] for s, e in clips] + ([[0, RNG.randint(0, 3)]] if RNG.random() < .7 else [])
            best = -1
            for k in range(1, len(clips) + 1):
                if any(all(any(s <= x and x + 1 <= e for s, e in c) for x in range(T)) for c in itertools.combinations(clips, k)):
                    best = k
                    break
            self.assertEqual(N['video_stitching']([list(c) for c in clips], T), best, (clips, T))
        for _ in range(300):
            n = RNG.randint(1, 9)
            ranges = [RNG.randint(0, 3) for _ in range(n + 1)]
            best = -1
            for k in range(1, n + 2):
                if any(all(any(i - ranges[i] <= x and x + 1 <= i + ranges[i] for i in c) for x in range(n))
                       for c in itertools.combinations(range(n + 1), k)):
                    best = k
                    break
            self.assertEqual(N['min_taps'](n, ranges), best, (n, ranges))

    def test_rooms_merge(self):
        N = ns('01_interval_problems')
        for _ in range(300):
            iv = rand_intervals(RNG.randint(0, 10))
            want = max([sum(1 for s, e in iv if s <= t < e) for t in range(40)], default=0)
            self.assertEqual(N['min_meeting_rooms']([list(x) for x in iv]), want)
            self.assertEqual(N['min_meeting_rooms_sweep'](iv), want)
            covered = sorted({t for s, e in iv for t in range(2 * s, 2 * e + 1)})
            want_m = []
            for t in covered:
                if want_m and t == want_m[-1][1] + 1:
                    want_m[-1][1] = t
                else:
                    want_m.append([t, t])
            want_m = [[a // 2, b // 2] for a, b in want_m]
            self.assertEqual(N['merge']([list(x) for x in iv]), want_m)
            base = N['merge']([list(x) for x in iv])
            new = rand_intervals(1)[0]
            self.assertEqual(N['insert']([list(x) for x in base], list(new)), N['merge'](base + [list(new)]))

    def test_cpp(self):
        out = run_cpp(CH, '01_interval_problems', ('maxNonOverlapping', 'minMeetingRooms', 'mergeIntervals'), """
int main() {
    cout << maxNonOverlapping({{1, 2}, {2, 3}, {3, 4}, {1, 3}}) << ' ';
    vector<vector<int>> a = {{0, 30}, {5, 10}, {15, 20}};
    cout << minMeetingRooms(a) << ' ';
    vector<vector<int>> b = {{0, 5}, {5, 10}};
    cout << minMeetingRooms(b) << ' ';
    auto m = mergeIntervals({{1, 3}, {2, 6}, {8, 10}, {15, 18}, {1, 10}});
    for (auto &v : m) cout << v[0] << '-' << v[1] << ' ';
    cout << endl;
}
""")
        self.assertEqual(out.split(), ['3', '2', '1', '1-10', '15-18'])


class A02(unittest.TestCase):
    def test_pairing(self):
        N = ns('02_sequence_greedy')
        for _ in range(300):
            g = [RNG.randint(1, 6) for _ in range(RNG.randint(0, 6))]
            s = [RNG.randint(1, 6) for _ in range(RNG.randint(0, 6))]
            from functools import lru_cache

            @lru_cache(None)
            def best_match(i, mask):
                if i == len(g):
                    return 0
                r = best_match(i + 1, mask)
                for j in range(len(s)):
                    if not mask >> j & 1 and s[j] >= g[i]:
                        r = max(r, 1 + best_match(i + 1, mask | 1 << j))
                return r
            best = best_match(0, 0)
            self.assertEqual(N['find_content_children'](list(g), list(s)), best)
            people = [RNG.randint(1, 5) for _ in range(RNG.randint(1, 7))]
            limit = max(people) + RNG.randint(0, 4)

            # 暴力：最大配對數 m，答案 n - m
            def max_pairs(ps):
                if len(ps) < 2:
                    return 0
                a = ps[0]
                best = max_pairs(ps[1:])
                for k in range(1, len(ps)):
                    if a + ps[k] <= limit:
                        best = max(best, 1 + max_pairs(ps[1:k] + ps[k + 1:]))
                return best
            self.assertEqual(N['num_rescue_boats'](list(people), limit), len(people) - max_pairs(people))

    def test_jumps(self):
        N = ns('02_sequence_greedy')
        for _ in range(500):
            n = RNG.randint(1, 10)
            nums = [RNG.randint(0, 3) for _ in range(n)]
            dist = [0] + [None] * (n - 1)
            for i in range(n):
                if dist[i] is None:
                    continue
                for j in range(i + 1, min(n, i + nums[i] + 1)):
                    if dist[j] is None or dist[j] > dist[i] + 1:
                        dist[j] = dist[i] + 1
            self.assertEqual(N['can_jump'](nums), dist[-1] is not None)
            if dist[-1] is not None:
                self.assertEqual(N['jump'](nums), dist[-1])

    def test_gas_candy(self):
        N = ns('02_sequence_greedy')
        for _ in range(500):
            n = RNG.randint(1, 7)
            gas = [RNG.randint(0, 5) for _ in range(n)]
            cost = [RNG.randint(0, 5) for _ in range(n)]
            ok = []
            for s in range(n):
                tank, good = 0, True
                for k in range(n):
                    i = (s + k) % n
                    tank += gas[i] - cost[i]
                    if tank < 0:
                        good = False
                        break
                if good:
                    ok.append(s)
            got = N['can_complete_circuit'](gas, cost)
            if ok:
                self.assertIn(got, ok)
            else:
                self.assertEqual(got, -1)
            rt = [RNG.randint(0, 3) for _ in range(n)]
            best = None
            for c in itertools.product(range(1, n + 1), repeat=n):
                if all((rt[i] <= rt[i + 1] or c[i] > c[i + 1]) and (rt[i + 1] <= rt[i] or c[i + 1] > c[i]) for i in range(n - 1)):
                    if best is None or sum(c) < best:
                        best = sum(c)
            self.assertEqual(N['candy'](rt), best, rt)

    def test_lexi(self):
        N = ns('02_sequence_greedy')
        for _ in range(300):
            num = ''.join(RNG.choice('0123459') for _ in range(RNG.randint(1, 7)))
            k = RNG.randint(0, len(num))
            cands = [''.join(num[i] for i in range(len(num)) if i not in set(rm)) for rm in itertools.combinations(range(len(num)), k)]
            want = str(min(int(c) if c else 0 for c in cands))
            self.assertEqual(N['remove_kdigits'](num, k), want, (num, k))
            s = ''.join(RNG.choice('abcd') for _ in range(RNG.randint(1, 8)))
            letters = set(s)
            subs = {''.join(c) for c in itertools.combinations(s, len(letters)) if set(c) == letters}
            self.assertEqual(N['remove_duplicate_letters'](s), min(subs))

    def test_queue(self):
        N = ns('02_sequence_greedy')
        for _ in range(200):
            n = RNG.randint(1, 7)
            q = [[RNG.randint(1, 5), 0] for _ in range(n)]
            for i, p in enumerate(q):
                p[1] = sum(1 for j in range(i) if q[j][0] >= p[0])
            shuffled = [list(p) for p in q]
            RNG.shuffle(shuffled)
            got = N['reconstruct_queue'](shuffled)
            self.assertEqual(sorted(map(tuple, got)), sorted(map(tuple, q)))
            for i, p in enumerate(got):
                self.assertEqual(p[1], sum(1 for j in range(i) if got[j][0] >= p[0]))

    def test_cpp(self):
        out = run_cpp(CH, '02_sequence_greedy', 'int jump(', """
int main() { vector<int> a = {2, 3, 1, 1, 4}, b = {0}, c = {2, 3, 0, 1, 4}; cout << jump(a) << ' ' << jump(b) << ' ' << jump(c) << endl; }
""")
        self.assertEqual(out.split(), ['2', '0', '2'])


class A03(unittest.TestCase):
    def test_sticks_tasks(self):
        N = ns('03_heap_greedy')
        for _ in range(200):
            sticks = [RNG.randint(1, 20) for _ in range(RNG.randint(1, 6))]

            def best(xs):
                if len(xs) == 1:
                    return 0
                return min(xs[i] + xs[j] + best([x for k, x in enumerate(xs) if k not in (i, j)] + [xs[i] + xs[j]])
                           for i in range(len(xs)) for j in range(i + 1, len(xs)))
            self.assertEqual(N['connect_sticks'](list(sticks)), best(sticks))
        for _ in range(300):
            tasks = [RNG.choice('ABCD') for _ in range(RNG.randint(1, 8))]
            n = RNG.randint(0, 3)
            # 暴力：BFS 每個時間單位選一個可做的任務或閒置
            want = None
            frontier = {(tuple(Counter(tasks)[c] for c in 'ABCD'), (0, 0, 0, 0))}
            t = 0
            while want is None:
                nxt = set()
                for cnt, cd in frontier:
                    if sum(cnt) == 0:
                        want = t
                        break
                    cd2 = tuple(max(0, x - 1) for x in cd)
                    nxt.add((cnt, cd2))
                    for i in range(4):
                        if cnt[i] and cd[i] == 0:
                            c = list(cnt)
                            c[i] -= 1
                            d = list(cd2)
                            d[i] = n
                            nxt.add((tuple(c), tuple(d)))
                frontier = nxt
                t += 1
            self.assertEqual(N['least_interval'](tasks, n), want, (tasks, n))
            self.assertEqual(N['least_interval_formula'](tasks, n), want, (tasks, n))

    def test_ipo_events(self):
        N = ns('03_heap_greedy')
        for _ in range(200):
            m = RNG.randint(1, 5)
            profits = [RNG.randint(0, 5) for _ in range(m)]
            capital = [RNG.randint(0, 6) for _ in range(m)]
            k, w = RNG.randint(1, m), RNG.randint(0, 3)
            best = w
            for order in itertools.permutations(range(m)):
                for kk in range(1, k + 1):
                    cur = w
                    ok = True
                    for i in order[:kk]:
                        if capital[i] > cur:
                            ok = False
                            break
                        cur += profits[i]
                    if ok:
                        best = max(best, cur)
            self.assertEqual(N['find_maximized_capital'](k, w, profits, capital), best)
        for _ in range(200):
            ev = []
            for _ in range(RNG.randint(1, 6)):
                s = RNG.randint(1, 6)
                ev.append([s, s + RNG.randint(0, 3)])

            def best_ev(i, used):
                if i == len(ev):
                    return 0
                r = best_ev(i + 1, used)
                for d in range(ev[i][0], ev[i][1] + 1):
                    if d not in used:
                        r = max(r, 1 + best_ev(i + 1, used | {d}))
                return r
            self.assertEqual(N['max_events']([list(e) for e in ev]), best_ev(0, frozenset()), ev)

    def test_regret(self):
        N = ns('03_heap_greedy')
        for _ in range(200):
            courses = [[RNG.randint(1, 5), RNG.randint(1, 12)] for _ in range(RNG.randint(1, 6))]
            best = 0
            for k in range(len(courses), 0, -1):
                for c in itertools.combinations(courses, k):
                    t, ok = 0, True
                    for d, last in sorted(c, key=lambda x: x[1]):
                        t += d
                        if t > last:
                            ok = False
                            break
                    if ok:
                        best = k
                        break
                if best:
                    break
            self.assertEqual(N['schedule_course']([list(c) for c in courses]), best)
        for _ in range(200):
            target = RNG.randint(1, 30)
            st = sorted(RNG.sample(range(1, target), min(target - 1, RNG.randint(0, 5)))) if target > 1 else []
            stations = [[p, RNG.randint(1, 10)] for p in st]
            sf = RNG.randint(1, 15)
            want = -1
            for k in range(0, len(stations) + 1):
                found = False
                for c in itertools.combinations(range(len(stations)), k):
                    fuel, ok = sf, True
                    for i, (p, g) in enumerate(stations + [[target, 0]]):
                        if fuel < p:
                            ok = False
                            break
                        if i in c:
                            fuel += g
                    if ok:
                        found = True
                        break
                if found:
                    want = k
                    break
            self.assertEqual(N['min_refuel_stops'](target, sf, [list(s) for s in stations]), want)

    def test_skyline(self):
        N = ns('03_heap_greedy')
        for _ in range(300):
            bs = []
            for _ in range(RNG.randint(1, 5)):
                l = RNG.randint(0, 10)
                bs.append([l, l + RNG.randint(1, 5), RNG.randint(1, 6)])
            xs = sorted({x for b in bs for x in b[:2]})
            want = []
            for x in xs:
                h = max([b[2] for b in bs if b[0] <= x < b[1]], default=0)
                if not want or want[-1][1] != h:
                    want.append([x, h])
            self.assertEqual(N['get_skyline']([list(b) for b in bs]), want, bs)

    def test_cpp(self):
        out = run_cpp(CH, '03_heap_greedy', 'connectSticks', """
int main() { vector<int> a = {2, 4, 3}, b = {1, 8, 3, 5}, c = {5}; cout << connectSticks(a) << ' ' << connectSticks(b) << ' ' << connectSticks(c) << endl; }
""")
        self.assertEqual(out.split(), ['14', '30', '0'])


class A04(unittest.TestCase):
    def test_grid(self):
        N = ns('04_astar')
        for _ in range(300):
            n = RNG.randint(1, 7)
            g = [[1 if RNG.random() < 0.3 else 0 for _ in range(n)] for _ in range(n)]
            want = -1
            if not g[0][0] and not g[n - 1][n - 1]:
                dist = {(0, 0): 1}
                q = deque([(0, 0)])
                while q:
                    r, c = q.popleft()
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            v = (r + dr, c + dc)
                            if 0 <= v[0] < n and 0 <= v[1] < n and not g[v[0]][v[1]] and v not in dist:
                                dist[v] = dist[(r, c)] + 1
                                q.append(v)
                want = dist.get((n - 1, n - 1), -1)
            self.assertEqual(N['shortest_path_binary_matrix'](g), want)

    def test_puzzle(self):
        N = ns('04_astar')
        goal = '123450'
        adj = {0: (1, 3), 1: (0, 2, 4), 2: (1, 5), 3: (0, 4), 4: (1, 3, 5), 5: (2, 4)}
        dist = {goal: 0}
        q = deque([goal])
        while q:
            s = q.popleft()
            z = s.index('0')
            for k in adj[z]:
                t = list(s)
                t[z], t[k] = t[k], t[z]
                t = ''.join(t)
                if t not in dist:
                    dist[t] = dist[s] + 1
                    q.append(t)
        perms = [''.join(p) for p in itertools.permutations('012345')]
        for s in RNG.sample(perms, 120) + ['123450', '412503', '123405']:
            board = [[int(c) for c in s[:3]], [int(c) for c in s[3:]]]
            self.assertEqual(N['sliding_puzzle'](board), dist.get(s, -1), s)

    def test_generic_weighted(self):
        N = ns('04_astar')
        for _ in range(100):
            R, C = RNG.randint(1, 6), RNG.randint(1, 6)
            cost = [[RNG.randint(1, 5) for _ in range(C)] for _ in range(R)]

            def neighbors(v):
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    u = (v[0] + dr, v[1] + dc)
                    if 0 <= u[0] < R and 0 <= u[1] < C:
                        yield u, cost[u[0]][u[1]]
            goal = (R - 1, C - 1)
            dist = {(0, 0): 0}
            pq = [(0, (0, 0))]
            while pq:
                d, v = heapq.heappop(pq)
                if d > dist[v]:
                    continue
                for u, w in neighbors(v):
                    if d + w < dist.get(u, 1e9):
                        dist[u] = d + w
                        heapq.heappush(pq, (d + w, u))
            h = lambda v: abs(v[0] - goal[0]) + abs(v[1] - goal[1])  # noqa: E731（每格至少花 1，可接納且一致）
            self.assertEqual(N['astar']((0, 0), goal, neighbors, h), dist[goal])

    def test_cpp(self):
        out = run_cpp(CH, '04_astar', 'astarGrid', """
int main() {
    vector<vector<int>> g = {{0,0,0,0},{1,1,1,0},{0,0,0,0},{0,1,1,1},{0,0,0,0}};
    vector<vector<int>> w = {{0,1},{1,0}};
    cout << astarGrid(g, {0, 0}, {4, 3}) << ' ' << astarGrid(w, {0, 0}, {1, 1}) << ' ' << astarGrid(g, {0, 0}, {0, 0}) << endl;
}
""")
        self.assertEqual(out.split(), ['13', '-1', '0'])


if __name__ == '__main__':
    unittest.main(verbosity=1)
