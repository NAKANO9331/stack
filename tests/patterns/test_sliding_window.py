"""滑動視窗範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_sliding_window.py
（也相容 pytest：pytest tests/patterns）
"""
import importlib.util
import random
from collections import Counter
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "code"
TRIALS = 600


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def subarrays(a):
    for i in range(len(a)):
        for j in range(i, len(a)):
            yield a[i:j + 1]


def rand_list(rng, lo, hi, max_len=9, min_len=0):
    return [rng.randint(lo, hi) for _ in range(rng.randint(min_len, max_len))]


# ---- 模板用的簡單視窗 ----
class SumWindow:
    def __init__(self): self.total = 0
    def add(self, x): self.total += x
    def remove(self, x): self.total -= x
    def value(self): return self.total


class SumLimitWindow(SumWindow):
    """合法 = 和不超過 limit"""
    def __init__(self, limit): super().__init__(); self.limit = limit
    def valid(self): return self.total <= self.limit


class SumAtLeastWindow(SumWindow):
    """合法 = 和至少 target"""
    def __init__(self, target): super().__init__(); self.target = target
    def valid(self): return self.total >= self.target


# ---- 四份模板 ----
def test_fixed_template():
    rng = random.Random(1)
    mod = load("fixed-window", "template")
    for _ in range(TRIALS):
        a = rand_list(rng, -5, 9, min_len=1)
        k = rng.randint(1, len(a))
        want = max(sum(a[i:i + k]) for i in range(len(a) - k + 1))
        assert mod.fixed_window(a, k, SumWindow()) == want, (a, k)
    # 視窗永遠湊不到 k 時沒有答案
    assert mod.fixed_window([1, 2], 3, SumWindow()) is None


def test_longest_template():
    rng = random.Random(2)
    mod = load("longest-window", "template")
    for _ in range(TRIALS):
        a = rand_list(rng, 0, 6)
        limit = rng.randint(0, 12)
        want = max([len(s) for s in subarrays(a) if sum(s) <= limit], default=0)
        assert mod.longest_window(a, SumLimitWindow(limit)) == want, (a, limit)


def test_shortest_template():
    rng = random.Random(3)
    mod = load("shortest-window", "template")
    for _ in range(TRIALS):
        a = rand_list(rng, 0, 6)
        target = rng.randint(1, 14)
        want = min([len(s) for s in subarrays(a) if sum(s) >= target], default=0)
        assert mod.shortest_window(a, SumAtLeastWindow(target)) == want, (a, target)


def test_count_template():
    rng = random.Random(4)
    mod = load("count-window", "template")
    for _ in range(TRIALS):
        a = rand_list(rng, 0, 6)
        limit = rng.randint(0, 12)
        want = sum(1 for s in subarrays(a) if sum(s) <= limit)
        assert mod.count_window(a, SumLimitWindow(limit)) == want, (a, limit)


# ---- 定長例題 ----
def test_lc643():
    rng = random.Random(10)
    f = load("fixed-window", "lc643").find_max_average
    for _ in range(TRIALS):
        a = rand_list(rng, -9, 9, min_len=1)
        k = rng.randint(1, len(a))
        want = max(sum(a[i:i + k]) for i in range(len(a) - k + 1)) / k
        assert abs(f(a, k) - want) < 1e-9, (a, k)


def test_lc1456():
    rng = random.Random(11)
    f = load("fixed-window", "lc1456").max_vowels
    for _ in range(TRIALS):
        s = "".join(rng.choice("abcde") for _ in range(rng.randint(1, 10)))
        k = rng.randint(1, len(s))
        want = max(sum(c in "aeiou" for c in s[i:i + k]) for i in range(len(s) - k + 1))
        assert f(s, k) == want, (s, k)


def test_lc567():
    rng = random.Random(12)
    f = load("fixed-window", "lc567").check_inclusion
    for _ in range(TRIALS):
        s1 = "".join(rng.choice("abc") for _ in range(rng.randint(1, 4)))
        s2 = "".join(rng.choice("abc") for _ in range(rng.randint(0, 9)))
        k = len(s1)
        want = any(sorted(s2[i:i + k]) == sorted(s1) for i in range(len(s2) - k + 1))
        assert f(s1, s2) == want, (s1, s2)


# ---- 不定長・最長例題 ----
def test_lc3():
    rng = random.Random(20)
    f = load("longest-window", "lc3").length_of_longest_substring
    for _ in range(TRIALS):
        s = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 10)))
        want = max([len(t) for t in subarrays(s) if len(set(t)) == len(t)], default=0)
        assert f(s) == want, s


def test_lc1004():
    rng = random.Random(21)
    f = load("longest-window", "lc1004").longest_ones
    for _ in range(TRIALS):
        a = rand_list(rng, 0, 1, max_len=12)
        k = rng.randint(0, 4)
        want = max([len(t) for t in subarrays(a) if t.count(0) <= k], default=0)
        assert f(a, k) == want, (a, k)


def test_lc904():
    rng = random.Random(22)
    f = load("longest-window", "lc904").total_fruit
    for _ in range(TRIALS):
        a = rand_list(rng, 0, 4, max_len=12, min_len=1)
        want = max(len(t) for t in subarrays(a) if len(set(t)) <= 2)
        assert f(a) == want, a


# ---- 不定長・最短例題 ----
def test_lc209():
    rng = random.Random(30)
    f = load("shortest-window", "lc209").min_sub_array_len
    for _ in range(TRIALS):
        a = rand_list(rng, 1, 7)
        target = rng.randint(1, 20)
        want = min([len(t) for t in subarrays(a) if sum(t) >= target], default=0)
        assert f(target, a) == want, (target, a)


def test_lc76():
    rng = random.Random(31)
    f = load("shortest-window", "lc76").min_window
    for _ in range(TRIALS):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 10)))
        t = "".join(rng.choice("abc") for _ in range(rng.randint(1, 4)))
        need = Counter(t)
        ok = [w for w in subarrays(s) if not (need - Counter(w))]
        got = f(s, t)
        if not ok:
            assert got == "", (s, t, got)
        else:
            assert len(got) == min(len(w) for w in ok), (s, t, got)
            assert not (need - Counter(got)) and got in s, (s, t, got)


# ---- 不定長・計數例題 ----
def test_lc713():
    rng = random.Random(40)
    f = load("count-window", "lc713").num_subarray_product_less_than_k
    for _ in range(TRIALS):
        a = rand_list(rng, 1, 6)
        k = rng.randint(0, 40)
        prod = lambda t: __import__("math").prod(t)
        want = sum(1 for t in subarrays(a) if prod(t) < k)
        assert f(a, k) == want, (a, k)


def test_lc930():
    rng = random.Random(41)
    f = load("count-window", "lc930").num_subarrays_with_sum
    for _ in range(TRIALS):
        a = rand_list(rng, 0, 1, max_len=12)
        goal = rng.randint(0, 4)
        want = sum(1 for t in subarrays(a) if sum(t) == goal)
        assert f(a, goal) == want, (a, goal)


def test_lc992():
    rng = random.Random(42)
    f = load("count-window", "lc992").subarrays_with_k_distinct
    for _ in range(TRIALS):
        a = rand_list(rng, 1, 4, max_len=12)
        k = rng.randint(1, 4)
        want = sum(1 for t in subarrays(a) if len(set(t)) == k)
        assert f(a, k) == want, (a, k)


if __name__ == "__main__":
    tests = [(n, fn) for n, fn in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print(f"ok  {name}")
    print(f"\n{len(tests)} tests passed")
