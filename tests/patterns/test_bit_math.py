"""位元運算與數論範例的正確性測試：對照內建函式與暴力解。

執行：python3 tests/patterns/test_bit_math.py
"""
import importlib.util
import random
from itertools import combinations, permutations, product
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "code"


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod



def test_bit():
    rng = random.Random(1)
    t, a, b, c = (load("bit-basic", n) for n in ("template", "lc191", "lc231", "lc338"))
    for n in list(range(0, 80)) + [rng.randint(0, 2 ** 30) for _ in range(100)]:
        assert t.hamming_weight(n) == a.hamming_weight(n) == bin(n).count("1")
        assert b.is_power_of_two(n) == (n > 0 and bin(n).count("1") == 1)
    for n in range(0, 40):
        assert c.count_bits(n) == [bin(i).count("1") for i in range(n + 1)]
    t, a, b, c = (load("bit-xor", n) for n in ("template", "lc136", "lc260", "lc1310"))
    for _ in range(300):
        vals = rng.sample(range(0, 50), rng.randint(1, 6))
        nums = [v for v in vals for _ in (0, 1)]
        rng.shuffle(nums)
        one = rng.randint(100, 200)
        nums2 = nums + [one]
        assert t.single_number(nums2) == a.single_number(nums2) == one
        two = rng.sample(range(100, 200), 2)
        got = b.single_number_iii(nums + two)
        assert sorted(got) == sorted(two)
        arr = [rng.randint(0, 30) for _ in range(rng.randint(1, 8))]
        qs = []
        for _ in range(5):
            l = rng.randrange(len(arr))
            qs.append([l, rng.randrange(l, len(arr))])
        want = []
        for l, r in qs:
            v = 0
            for x in arr[l:r + 1]:
                v ^= x
            want.append(v)
        assert c.xor_queries(arr, qs) == want


def test_math():
    from math import gcd as g
    from collections import Counter
    rng = random.Random(2)
    t, a, b, c = (load("math-gcd", n) for n in ("template", "lc1071", "lc914", "lc1979"))
    for _ in range(400):
        x, y = rng.randint(0, 200), rng.randint(0, 200)
        assert t.gcd(x, y) == g(x, y)
        unit = "".join(rng.choice("AB") for _ in range(rng.randint(1, 3)))
        s1 = unit * rng.randint(1, 4)
        s2 = (unit if rng.random() < 0.7 else "A") * rng.randint(1, 4)
        want = ""
        for L in range(min(len(s1), len(s2)), 0, -1):
            d = s1[:L]
            if len(s1) % L == 0 and len(s2) % L == 0 and d * (len(s1) // L) == s1 and d * (len(s2) // L) == s2:
                want = d
                break
        assert a.gcd_of_strings(s1, s2) == want
        deck = [rng.randint(0, 3) for _ in range(rng.randint(1, 8))]
        cnt = Counter(deck)
        want = any(all(v % X == 0 for v in cnt.values()) for X in range(2, len(deck) + 1))
        assert b.has_groups_size_x(deck) == want
        nums = [rng.randint(1, 60) for _ in range(rng.randint(2, 6))]
        from functools import reduce
        assert c.find_gcd(nums) == g(max(nums), min(nums))
    t, a, b, c = (load("math-sieve", n) for n in ("template", "lc204", "lc2523", "lc2761"))

    def isp(x):
        return x > 1 and all(x % d for d in range(2, int(x ** 0.5) + 1))
    for n in range(0, 120):
        want = sum(isp(x) for x in range(n))
        assert t.count_primes(n) == a.count_primes(n) == want
    for _ in range(200):
        l = rng.randint(1, 60)
        r = rng.randint(l, 90)
        ps = [x for x in range(l, r + 1) if isp(x)]
        want = [-1, -1]
        for p, q in zip(ps, ps[1:]):
            if want[0] == -1 or q - p < want[1] - want[0]:
                want = [p, q]
        assert b.closest_primes(l, r) == want
    for n in range(1, 80):
        assert c.find_prime_pairs(n) == [[x, n - x] for x in range(2, n // 2 + 1) if isp(x) and isp(n - x)]


if __name__ == "__main__":
    tests = [test_bit, test_math]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
