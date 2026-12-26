"""雙指標範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_two_pointers.py
"""
import importlib.util
import random
from itertools import combinations
from math import isqrt
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "code"
TRIALS = 600


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_two_sum_sorted_template_and_lc167():
    t = load("opposite-sum", "template").two_sum_sorted
    f = load("opposite-sum", "lc167").two_sum
    rng = random.Random(1)
    for _ in range(TRIALS):
        a = sorted(rng.randint(-8, 8) for _ in range(rng.randint(2, 9)))
        target = rng.randint(-12, 12)
        exists = any(a[i] + a[j] == target for i, j in combinations(range(len(a)), 2))
        r = t(a, target)
        if exists:
            assert r[0] < r[1] and a[r[0]] + a[r[1]] == target, (a, target, r)
        else:
            assert r == [-1, -1]
        r2 = f(a, target)
        assert bool(r2) == exists
        if exists:
            assert r2[0] < r2[1] and a[r2[0] - 1] + a[r2[1] - 1] == target


def test_lc15():
    f = load("opposite-sum", "lc15").three_sum
    rng = random.Random(2)
    for _ in range(TRIALS):
        a = [rng.randint(-5, 5) for _ in range(rng.randint(0, 9))]
        want = sorted({tuple(sorted(c)) for c in combinations(a, 3) if sum(c) == 0})
        got = sorted(tuple(x) for x in f(list(a)))
        assert got == want, (a, got, want)
        assert len(got) == len(set(got)), "結果不能重複"


def test_lc633():
    f = load("opposite-sum", "lc633").judge_square_sum
    for c in range(0, 600):
        want = any(a * a + b * b == c for a in range(isqrt(c) + 1) for b in range(isqrt(c) + 1))
        assert f(c) == want, c


def test_lc11_and_template():
    t = load("opposite-shrink", "template").max_area
    f = load("opposite-shrink", "lc11").max_area
    rng = random.Random(3)
    for _ in range(TRIALS):
        h = [rng.randint(0, 12) for _ in range(rng.randint(2, 9))]
        want = max(min(h[i], h[j]) * (j - i) for i, j in combinations(range(len(h)), 2))
        assert t(h) == f(h) == want, h
    assert f([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49


def test_lc42():
    f = load("opposite-shrink", "lc42").trap
    rng = random.Random(4)
    for _ in range(TRIALS):
        h = [rng.randint(0, 6) for _ in range(rng.randint(0, 10))]
        want = sum(max(0, min(max(h[: i + 1]), max(h[i:])) - h[i]) for i in range(len(h)))
        assert f(h) == want, h
    assert f([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]) == 6


def test_lc125():
    f = load("opposite-shrink", "lc125").is_palindrome
    rng = random.Random(5)
    alphabet = "aAbB1 ,:"
    for _ in range(TRIALS):
        s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 9)))
        clean = [c.lower() for c in s if c.isalnum()]
        assert f(s) == (clean == clean[::-1]), s
    assert f("A man, a plan, a canal: Panama") and not f("race a car")


def check_inplace(fn, make_args, keep):
    rng = random.Random(6)
    for _ in range(TRIALS):
        nums, extra = make_args(rng)
        want = keep(list(nums), *extra)
        work = list(nums)
        k = fn(work, *extra)
        assert k == len(want) and work[:k] == want, (nums, extra, work[:k], want)


def test_lc26_and_template():
    t = load("same-direction", "template").remove_duplicates
    f = load("same-direction", "lc26").remove_duplicates
    mk = lambda rng: (sorted(rng.randint(0, 5) for _ in range(rng.randint(0, 10))), ())
    keep = lambda a: sorted(set(a))
    check_inplace(t, mk, keep)
    check_inplace(f, mk, keep)


def test_lc27():
    f = load("same-direction", "lc27").remove_element
    mk = lambda rng: ([rng.randint(0, 4) for _ in range(rng.randint(0, 10))], (rng.randint(0, 4),))
    check_inplace(f, mk, lambda a, v: [x for x in a if x != v])


def test_lc80():
    f = load("same-direction", "lc80").remove_duplicates
    mk = lambda rng: (sorted(rng.randint(0, 4) for _ in range(rng.randint(0, 12))), ())

    def keep(a):
        out = []
        for x in a:
            if out.count(x) < 2:
                out.append(x)
        return out

    check_inplace(f, mk, keep)


if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for name, fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
