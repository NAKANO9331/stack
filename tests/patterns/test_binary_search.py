"""二分搜尋範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_binary_search.py
（也相容 pytest：pytest tests/patterns）
"""
import bisect
import importlib.util
import random
from math import ceil
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "code"
TRIALS = 800


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sorted_list(rng, lo=-6, hi=6, max_len=10, min_len=0):
    return sorted(rng.randint(lo, hi) for _ in range(rng.randint(min_len, max_len)))


# ---------- lower-bound ----------
def test_lower_bound_template():
    f = load("lower-bound", "template").lower_bound
    rng = random.Random(1)
    for _ in range(TRIALS):
        a = sorted_list(rng)
        t = rng.randint(-8, 8)
        assert f(a, t) == bisect.bisect_left(a, t), (a, t)


def test_lc35():
    f = load("lower-bound", "lc35").search_insert
    rng = random.Random(2)
    for _ in range(TRIALS):
        a = sorted(set(sorted_list(rng)))
        t = rng.randint(-8, 8)
        assert f(a, t) == bisect.bisect_left(a, t)
    assert f([1, 3, 5, 6], 5) == 2 and f([1, 3, 5, 6], 2) == 1 and f([1, 3, 5, 6], 7) == 4


def test_lc34():
    f = load("lower-bound", "lc34").search_range
    rng = random.Random(3)
    for _ in range(TRIALS):
        a = sorted_list(rng)
        t = rng.randint(-8, 8)
        idx = [i for i, x in enumerate(a) if x == t]
        want = [idx[0], idx[-1]] if idx else [-1, -1]
        assert f(a, t) == want, (a, t)


def test_lc744():
    f = load("lower-bound", "lc744").next_greatest_letter
    rng = random.Random(4)
    for _ in range(TRIALS):
        letters = sorted(set(rng.choice("abcdefghij") for _ in range(rng.randint(2, 8))))
        if len(letters) < 2:
            continue
        t = rng.choice("abcdefghij")
        bigger = [c for c in letters if c > t]
        want = bigger[0] if bigger else letters[0]
        assert f(letters, t) == want, (letters, t)


# ---------- monotone-judgment ----------
def rotated(rng):
    n = rng.randint(1, 10)
    a = sorted(rng.sample(range(-20, 20), n))
    k = rng.randint(0, n - 1)
    return a[k:] + a[:k]


def test_find_min_template_and_lc153():
    t = load("monotone-judgment", "template").find_min
    f = load("monotone-judgment", "lc153").find_min
    rng = random.Random(5)
    for _ in range(TRIALS):
        a = rotated(rng)
        assert t(a) == min(a) == f(a), a


def test_lc162():
    f = load("monotone-judgment", "lc162").find_peak_element
    rng = random.Random(6)
    for _ in range(TRIALS):
        n = rng.randint(1, 10)
        a = [rng.randint(-9, 9)]
        while len(a) < n:
            x = rng.randint(-9, 9)
            if x != a[-1]:
                a.append(x)
        i = f(a)
        left = a[i - 1] if i > 0 else float("-inf")
        right = a[i + 1] if i < len(a) - 1 else float("-inf")
        assert left < a[i] > right, (a, i)


def test_lc540():
    f = load("monotone-judgment", "lc540").single_non_duplicate
    rng = random.Random(7)
    for _ in range(TRIALS):
        vals = sorted(rng.sample(range(-30, 30), rng.randint(1, 8)))
        single = rng.choice(vals)
        a = sorted([v for v in vals for _ in range(1 if v == single else 2)])
        assert f(a) == single, a


# ---------- answer-min ----------
def brute_speed(piles, h):
    v = 1
    while sum(ceil(p / v) for p in piles) > h:
        v += 1
    return v


def test_lc875_and_template():
    t = load("answer-min", "template").min_eating_speed
    f = load("answer-min", "lc875").min_eating_speed
    rng = random.Random(8)
    for _ in range(TRIALS):
        piles = [rng.randint(1, 30) for _ in range(rng.randint(1, 6))]
        h = rng.randint(len(piles), len(piles) + 20)
        assert t(piles, h) == f(piles, h) == brute_speed(piles, h), (piles, h)
    assert f([3, 6, 7, 11], 8) == 4 and f([30, 11, 23, 4, 20], 5) == 30 and f([30, 11, 23, 4, 20], 6) == 23


def test_lc1011():
    f = load("answer-min", "lc1011").ship_within_days
    rng = random.Random(9)
    for _ in range(TRIALS):
        w = [rng.randint(1, 12) for _ in range(rng.randint(1, 8))]
        d = rng.randint(1, len(w))

        def days_needed(cap):
            need, load = 1, 0
            for x in w:
                if load + x > cap:
                    need, load = need + 1, 0
                load += x
            return need

        cap = max(w)
        while days_needed(cap) > d:
            cap += 1
        assert f(w, d) == cap, (w, d)
    assert f([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5) == 15


def test_lc410():
    f = load("answer-min", "lc410").split_array
    rng = random.Random(10)

    def brute(nums, k):
        n = len(nums)
        best = [float("inf")]

        def go(i, left, cur_max):
            if left == 1:
                best[0] = min(best[0], max(cur_max, sum(nums[i:])))
                return
            for j in range(i + 1, n - left + 2):
                go(j, left - 1, max(cur_max, sum(nums[i:j])))

        go(0, k, 0)
        return best[0]

    for _ in range(300):
        nums = [rng.randint(0, 9) for _ in range(rng.randint(1, 7))]
        k = rng.randint(1, len(nums))
        assert f(nums, k) == brute(nums, k), (nums, k)
    assert f([7, 2, 5, 10, 8], 2) == 18


# ---------- answer-max ----------
def test_lc2226_and_template():
    t = load("answer-max", "template").maximum_candies
    f = load("answer-max", "lc2226").maximum_candies
    rng = random.Random(11)
    for _ in range(TRIALS):
        c = [rng.randint(1, 20) for _ in range(rng.randint(1, 6))]
        k = rng.randint(1, 30)
        want = 0
        for x in range(1, max(c) + 1):
            if sum(v // x for v in c) >= k:
                want = x
        assert t(c, k) == f(c, k) == want, (c, k)
    assert f([5, 8, 6], 3) == 5 and f([2, 5], 11) == 0


def test_lc1552():
    f = load("answer-max", "lc1552").max_distance
    rng = random.Random(12)
    for _ in range(TRIALS):
        pos = rng.sample(range(1, 40), rng.randint(2, 8))
        m = rng.randint(2, len(pos))
        s = sorted(pos)
        want = 0
        for d in range(1, s[-1] - s[0] + 1):
            cnt, last = 1, s[0]
            for p in s[1:]:
                if p - last >= d:
                    cnt, last = cnt + 1, p
            if cnt >= m:
                want = d
        assert f(pos, m) == want, (pos, m)
    assert f([1, 2, 3, 4, 7], 3) == 3 and f([5, 4, 3, 2, 1, 1000000000], 2) == 999999999


def test_lc1802():
    f = load("answer-max", "lc1802").max_value
    rng = random.Random(13)
    for _ in range(TRIALS):
        n = rng.randint(1, 9)
        index = rng.randint(0, n - 1)
        max_sum = rng.randint(n, n + 40)
        want = 1
        for x in range(1, max_sum + 1):
            arr = [max(x - abs(i - index), 1) for i in range(n)]
            if sum(arr) <= max_sum:
                want = x
        assert f(n, index, max_sum) == want, (n, index, max_sum)
    assert f(4, 2, 6) == 2 and f(6, 1, 10) == 3


if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for name, fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
