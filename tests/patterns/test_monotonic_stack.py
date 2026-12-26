"""單調堆疊／單調佇列範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_monotonic_stack.py
"""
import importlib.util
import random
from itertools import combinations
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


def subarrays(a):
    for i in range(len(a)):
        for j in range(i, len(a)):
            yield a[i:j + 1]


# ---------- next-greater ----------
def brute_next_greater(a):
    out = []
    for i, x in enumerate(a):
        out.append(next((j for j in range(i + 1, len(a)) if a[j] > x), -1))
    return out


def test_next_greater_template():
    f = load("next-greater", "template").next_greater
    rng = random.Random(1)
    for _ in range(TRIALS):
        a = rand_list(rng, 0, 6)
        assert f(a) == brute_next_greater(a), a


def test_lc739():
    f = load("next-greater", "lc739").daily_temperatures
    rng = random.Random(2)
    for _ in range(TRIALS):
        a = rand_list(rng, 30, 40)
        want = [(j - i if j != -1 else 0) for i, j in enumerate(brute_next_greater(a))]
        assert f(a) == want, a


def test_lc496():
    f = load("next-greater", "lc496").next_greater_element
    rng = random.Random(3)
    for _ in range(TRIALS):
        nums2 = rng.sample(range(0, 12), rng.randint(1, 8))
        nums1 = rng.sample(nums2, rng.randint(1, len(nums2)))
        want = []
        for x in nums1:
            i = nums2.index(x)
            want.append(next((y for y in nums2[i + 1:] if y > x), -1))
        assert f(nums1, nums2) == want


def test_lc503():
    f = load("next-greater", "lc503").next_greater_elements
    rng = random.Random(4)
    for _ in range(TRIALS):
        a = rand_list(rng, 0, 6)
        n = len(a)
        want = [next((a[(i + d) % n] for d in range(1, n) if a[(i + d) % n] > a[i]), -1) for i in range(n)]
        assert f(a) == want, a


# ---------- rectangle ----------
def test_lc84_and_template():
    t = load("rectangle", "template").largest_rectangle
    f = load("rectangle", "lc84").largest_rectangle_area
    rng = random.Random(5)
    for _ in range(TRIALS):
        h = rand_list(rng, 0, 7)
        want = max(min(s) * len(s) for s in subarrays(h))
        assert t(list(h)) == f(list(h)) == want, h
    assert f([2, 1, 5, 6, 2, 3]) == 10


def test_lc907():
    f = load("rectangle", "lc907").sum_subarray_mins
    rng = random.Random(6)
    for _ in range(TRIALS):
        a = rand_list(rng, 1, 6)
        want = sum(min(s) for s in subarrays(a)) % (10**9 + 7)
        assert f(list(a)) == want, a
    assert f([3, 1, 2, 4]) == 17


def test_lc1856():
    f = load("rectangle", "lc1856").max_sum_min_product
    rng = random.Random(7)
    for _ in range(TRIALS):
        a = rand_list(rng, 1, 8)
        want = max(min(s) * sum(s) for s in subarrays(a)) % (10**9 + 7)
        assert f(list(a)) == want, a
    assert f([1, 2, 3, 2]) == 14


# ---------- lexicographic ----------
def brute_remove_k(num, k):
    best = None
    n = len(num)
    for keep in combinations(range(n), n - k):
        s = "".join(num[i] for i in keep).lstrip("0") or "0"
        key = (len(s), s)
        if best is None or key < best[0]:
            best = (key, s)
    return best[1]


def test_lc402_and_template():
    t = load("lexicographic", "template").remove_k_digits
    f = load("lexicographic", "lc402").remove_kdigits
    rng = random.Random(8)
    for _ in range(TRIALS):
        num = "".join(rng.choice("0123456789") for _ in range(rng.randint(1, 8)))
        k = rng.randint(0, len(num))
        want = brute_remove_k(num, k) if k < len(num) else "0"
        assert t(num, k) == f(num, k) == want, (num, k)
    assert f("1432219", 3) == "1219" and f("10200", 1) == "200"


def test_lc316():
    f = load("lexicographic", "lc316").remove_duplicate_letters
    rng = random.Random(9)
    for _ in range(TRIALS):
        s = "".join(rng.choice("abcd") for _ in range(rng.randint(1, 9)))
        letters = sorted(set(s))
        best = None
        for keep in range(1 << len(s)):
            sub = "".join(s[i] for i in range(len(s)) if keep >> i & 1)
            if sorted(sub) == letters and len(set(sub)) == len(sub):
                if best is None or sub < best:
                    best = sub
        assert f(s) == best, s
    assert f("bcabc") == "abc" and f("cbacdcbc") == "acdb"


def test_lc1673():
    f = load("lexicographic", "lc1673").most_competitive
    rng = random.Random(10)
    for _ in range(TRIALS):
        a = rand_list(rng, 1, 6)
        k = rng.randint(1, len(a))
        want = min(list(c) for c in combinations(a, k))
        assert f(list(a), k) == want, (a, k)


# ---------- monotone-queue ----------
def test_lc239_and_template():
    t = load("monotone-queue", "template").max_sliding_window
    f = load("monotone-queue", "lc239").max_sliding_window
    rng = random.Random(11)
    for _ in range(TRIALS):
        a = rand_list(rng, -5, 9)
        k = rng.randint(1, len(a))
        want = [max(a[i:i + k]) for i in range(len(a) - k + 1)]
        assert t(a, k) == f(a, k) == want, (a, k)


def test_lc1438():
    f = load("monotone-queue", "lc1438").longest_subarray
    rng = random.Random(12)
    for _ in range(TRIALS):
        a = rand_list(rng, 1, 9)
        limit = rng.randint(0, 6)
        want = max(len(s) for s in subarrays(a) if max(s) - min(s) <= limit) if any(True for _ in subarrays(a)) else 0
        assert f(a, limit) == want, (a, limit)


def test_lc2398():
    f = load("monotone-queue", "lc2398").maximum_robots
    rng = random.Random(13)
    for _ in range(TRIALS):
        n = rng.randint(1, 8)
        charge = [rng.randint(1, 9) for _ in range(n)]
        run = [rng.randint(1, 5) for _ in range(n)]
        budget = rng.randint(1, 60)
        want = 0
        for i in range(n):
            for j in range(i, n):
                cost = max(charge[i:j + 1]) + (j - i + 1) * sum(run[i:j + 1])
                if cost <= budget:
                    want = max(want, j - i + 1)
        assert f(charge, run, budget) == want, (charge, run, budget)


if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for name, fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
