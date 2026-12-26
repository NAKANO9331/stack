"""前綴和／差分範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_prefix_sum.py
"""
import importlib.util
import random
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "code"
TRIALS = 500


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rand_list(rng, lo, hi, min_len=1, max_len=9):
    return [rng.randint(lo, hi) for _ in range(rng.randint(min_len, max_len))]


def test_prefix_template_and_lc303():
    T = load("prefix-range", "template").PrefixSum
    N = load("prefix-range", "lc303").NumArray
    rng = random.Random(1)
    for _ in range(TRIALS):
        a = rand_list(rng, -9, 9)
        t, n = T(a), N(a)
        for _ in range(10):
            l = rng.randrange(len(a))
            r = rng.randrange(l, len(a))
            assert t.query(l, r) == n.sumRange(l, r) == sum(a[l:r + 1])


def test_lc304():
    N = load("prefix-range", "lc304").NumMatrix
    rng = random.Random(2)
    for _ in range(300):
        m, n = rng.randint(1, 5), rng.randint(1, 5)
        mat = [[rng.randint(-5, 5) for _ in range(n)] for _ in range(m)]
        nm = N(mat)
        for _ in range(10):
            r1, c1 = rng.randrange(m), rng.randrange(n)
            r2, c2 = rng.randrange(r1, m), rng.randrange(c1, n)
            want = sum(mat[i][j] for i in range(r1, r2 + 1) for j in range(c1, c2 + 1))
            assert nm.sumRegion(r1, c1, r2, c2) == want


def test_lc724():
    f = load("prefix-range", "lc724").pivot_index
    rng = random.Random(3)
    for _ in range(TRIALS):
        a = rand_list(rng, -4, 4)
        want = next((i for i in range(len(a)) if sum(a[:i]) == sum(a[i + 1:])), -1)
        assert f(a) == want, a


def test_lc560_and_template():
    t = load("prefix-hash", "template").subarray_sum
    f = load("prefix-hash", "lc560").subarray_sum
    rng = random.Random(4)
    for _ in range(TRIALS):
        a = rand_list(rng, -3, 4)
        k = rng.randint(-4, 6)
        want = sum(1 for i in range(len(a)) for j in range(i, len(a)) if sum(a[i:j + 1]) == k)
        assert t(a, k) == f(a, k) == want, (a, k)


def test_lc974():
    f = load("prefix-hash", "lc974").subarrays_div_by_k
    rng = random.Random(5)
    for _ in range(TRIALS):
        a = rand_list(rng, -9, 9)
        k = rng.randint(2, 6)
        want = sum(1 for i in range(len(a)) for j in range(i, len(a)) if sum(a[i:j + 1]) % k == 0)
        assert f(a, k) == want, (a, k)


def test_lc525():
    f = load("prefix-hash", "lc525").find_max_length
    rng = random.Random(6)
    for _ in range(TRIALS):
        a = rand_list(rng, 0, 1)
        want = max([j - i + 1 for i in range(len(a)) for j in range(i, len(a)) if a[i:j + 1].count(0) == a[i:j + 1].count(1)] or [0])
        assert f(a) == want, a


def test_diff_template():
    f = load("difference-array", "template").apply_range_adds
    rng = random.Random(7)
    for _ in range(TRIALS):
        n = rng.randint(1, 9)
        ups = []
        for _ in range(rng.randint(0, 6)):
            l = rng.randrange(n)
            ups.append((l, rng.randrange(l, n), rng.randint(-5, 5)))
        want = [0] * n
        for l, r, v in ups:
            for i in range(l, r + 1):
                want[i] += v
        assert f(n, ups) == want, (n, ups)


def test_lc1094():
    f = load("difference-array", "lc1094").car_pooling
    rng = random.Random(8)
    for _ in range(TRIALS):
        trips = []
        for _ in range(rng.randint(1, 5)):
            s = rng.randint(0, 8)
            trips.append([rng.randint(1, 6), s, rng.randint(s + 1, 10)])
        cap = rng.randint(1, 12)
        want = all(sum(p for p, s, e in trips if s <= x < e) <= cap for x in range(11))
        assert f(trips, cap) == want, (trips, cap)


def test_lc1109():
    f = load("difference-array", "lc1109").corp_flight_bookings
    rng = random.Random(9)
    for _ in range(TRIALS):
        n = rng.randint(1, 8)
        bk = []
        for _ in range(rng.randint(1, 5)):
            a = rng.randint(1, n)
            bk.append([a, rng.randint(a, n), rng.randint(1, 9)])
        want = [sum(s for a, b, s in bk if a <= i <= b) for i in range(1, n + 1)]
        assert f(bk, n) == want, (bk, n)


def test_lc2381():
    f = load("difference-array", "lc2381").shifting_letters
    rng = random.Random(10)
    for _ in range(TRIALS):
        n = rng.randint(1, 8)
        s = "".join(rng.choice("abcxyz") for _ in range(n))
        sh = []
        for _ in range(rng.randint(0, 5)):
            a = rng.randrange(n)
            sh.append([a, rng.randrange(a, n), rng.randint(0, 1)])
        chars = [ord(c) - 97 for c in s]
        for a, b, d in sh:
            for i in range(a, b + 1):
                chars[i] = (chars[i] + (1 if d else -1)) % 26
        assert f(s, sh) == "".join(chr(c + 97) for c in chars), (s, sh)


if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for name, fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
