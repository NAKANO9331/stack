"""堆積範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_heap.py
"""
import importlib.util
import random
from itertools import product
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "code"
TRIALS = 400


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_top_k():
    rng = random.Random(1)
    t, a, b, c = (load("top-k", n) for n in ("template", "lc3275", "lc1738", "lc703"))
    for _ in range(TRIALS):
        nums = [rng.randint(-5, 9) for _ in range(rng.randint(1, 9))]
        k = rng.randint(1, len(nums))
        assert t.kth_largest(nums, k) == sorted(nums, reverse=True)[k - 1]
        # LC 703：資料流
        kl = c.KthLargest(k, nums[:2])
        seen = list(nums[:2])
        for x in nums[2:]:
            seen.append(x)
            got = kl.add(x)
            if len(seen) >= k:
                assert got == sorted(seen, reverse=True)[k - 1]
        # LC 3275：每次查詢後的第 k 近距離
        qs = [[rng.randint(-4, 4), rng.randint(-4, 4)] for _ in range(rng.randint(1, 8))]
        want = []
        for i in range(len(qs)):
            ds = sorted(abs(x) + abs(y) for x, y in qs[: i + 1])
            want.append(ds[k - 1] if len(ds) >= k else -1)
        assert a.results_array(qs, k) == want
        # LC 1738：前綴異或的第 k 大
        m, n = rng.randint(1, 3), rng.randint(1, 3)
        mat = [[rng.randint(0, 9) for _ in range(n)] for _ in range(m)]
        vals = []
        for i in range(m):
            for j in range(n):
                v = 0
                for x in range(i + 1):
                    for y in range(j + 1):
                        v ^= mat[x][y]
                vals.append(v)
        kk = rng.randint(1, len(vals))
        assert b.kth_largest_value(mat, kk) == sorted(vals, reverse=True)[kk - 1]


def test_greedy_heap():
    rng = random.Random(2)
    t, a, b, c = (load("greedy-heap", n) for n in ("template", "lc1046", "lc1167", "lc3066"))

    def stones_brute(s):
        s = sorted(s)
        while len(s) > 1:
            x, y = s.pop(), s.pop()
            if x != y:
                s.append(x - y)
                s.sort()
        return s[0] if s else 0

    def sticks_brute(s):
        s = sorted(s)
        cost = 0
        while len(s) > 1:
            x, y = s[0], s[1]
            s = sorted(s[2:] + [x + y])
            cost += x + y
        return cost

    def ops_brute(nums, k):
        s = sorted(nums)
        ops = 0
        while s[0] < k:
            x, y = s[0], s[1]
            s = sorted(s[2:] + [min(x, y) * 2 + max(x, y)])
            ops += 1
        return ops

    for _ in range(TRIALS):
        s = [rng.randint(1, 12) for _ in range(rng.randint(1, 8))]
        assert t.last_stone_weight(s) == stones_brute(s) == a.last_stone_weight(s)
        assert b.connect_sticks(s) == sticks_brute(s)
        k = rng.randint(1, 30)
        nums = [rng.randint(1, 10) for _ in range(rng.randint(2, 8))]
        if max(nums) * 0 + sum(nums) >= 0:
            try:
                want = ops_brute(nums, k)
            except IndexError:
                continue                      # 題目保證有解；測資不保證的就略過
            assert c.min_operations(nums, k) == want


def test_sweep_heap():
    rng = random.Random(3)
    t, a, b, c = (load("sweep-heap", n) for n in ("template", "lc253", "lc1942", "lc1353"))

    def rooms_brute(iv):
        points = {x for s, e in iv for x in (s, e)}
        return max(sum(1 for s, e in iv if s <= p < e) for p in points)

    def chair_brute(times, target):
        n = len(times)
        events = sorted([(times[i][0], 1, i) for i in range(n)] + [(times[i][1], 0, i) for i in range(n)])
        seat = {}
        used = set()
        for _, kind, i in events:
            if kind == 0:
                used.discard(seat[i])
            else:
                s = 0
                while s in used:
                    s += 1
                seat[i] = s
                used.add(s)
                if i == target:
                    return s

    def events_brute(ev):
        days = sorted({d for s, e in ev for d in range(s, e + 1)})

        def go(i, taken):
            if i == len(ev):
                return 0
            best = go(i + 1, taken)
            s, e = ev[i]
            for d in range(s, e + 1):
                if d not in taken:
                    best = max(best, 1 + go(i + 1, taken | {d}))
            return best
        return go(0, frozenset())

    for _ in range(TRIALS):
        iv = []
        for _ in range(rng.randint(1, 7)):
            s = rng.randint(0, 10)
            iv.append([s, s + rng.randint(1, 6)])
        assert t.min_meeting_rooms(iv) == rooms_brute(iv) == a.min_meeting_rooms(iv)
        n = rng.randint(1, 6)
        arr = rng.sample(range(0, 20), n)
        times = [[x, x + rng.randint(1, 8)] for x in arr]
        tgt = rng.randrange(n)
        assert b.smallest_chair(times, tgt) == chair_brute(times, tgt)
        ev = []
        for _ in range(rng.randint(1, 6)):
            s = rng.randint(1, 5)
            ev.append([s, s + rng.randint(0, 3)])
        assert c.max_events(ev) == events_brute(ev), ev



if __name__ == "__main__":
    tests = [test_top_k, test_greedy_heap, test_sweep_heap]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
