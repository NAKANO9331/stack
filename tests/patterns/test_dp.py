"""動態規劃範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_dp.py
"""
import importlib.util
import random
from itertools import combinations, product
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "code"
TRIALS = 400


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_dp_linear():
    rng = random.Random(1)
    t, a, b, c = (load("dp-linear", n) for n in ("template", "lc198", "lc70", "lc746"))

    def rob_brute(nums):
        best = 0
        for mask in range(1 << len(nums)):
            if mask & (mask >> 1):
                continue
            best = max(best, sum(nums[i] for i in range(len(nums)) if mask >> i & 1))
        return best

    def climb_brute(n):
        return 1 if n <= 1 else climb_brute(n - 1) + climb_brute(n - 2)

    def cost_brute(cost, i=None):
        n = len(cost)
        if i is None:
            return min(cost_brute(cost, 0), cost_brute(cost, 1))
        if i >= n:
            return 0
        return cost[i] + min(cost_brute(cost, i + 1), cost_brute(cost, i + 2))

    for _ in range(TRIALS):
        nums = [rng.randint(0, 9) for _ in range(rng.randint(0, 10))]
        assert t.rob(nums) == a.rob(nums) == rob_brute(nums)
        n = rng.randint(1, 12)
        assert b.climb_stairs(n) == climb_brute(n)
        cost = [rng.randint(0, 9) for _ in range(rng.randint(2, 9))]
        assert c.min_cost_climbing_stairs(cost) == cost_brute(cost)


def test_knapsack():
    rng = random.Random(2)
    t, a, b, c = (load("knapsack", n) for n in ("template", "lc416", "lc494", "lc322"))
    for _ in range(TRIALS):
        nums = [rng.randint(1, 8) for _ in range(rng.randint(1, 8))]
        total = sum(nums)
        want = any(sum(s) * 2 == total for r in range(len(nums) + 1) for s in combinations(nums, r))
        assert t.can_partition(nums) == want == a.can_partition(nums)
        nums2 = [rng.randint(0, 5) for _ in range(rng.randint(1, 7))]
        target = rng.randint(-8, 8)
        ways = sum(1 for signs in product((1, -1), repeat=len(nums2)) if sum(s * x for s, x in zip(signs, nums2)) == target)
        assert b.find_target_sum_ways(nums2, target) == ways
        coins = rng.sample(range(1, 8), rng.randint(1, 3))
        amount = rng.randint(0, 15)
        best = [None]

        def go(rem, used):
            if rem == 0:
                best[0] = used if best[0] is None else min(best[0], used)
                return
            for x in coins:
                if x <= rem and (best[0] is None or used + 1 < best[0]):
                    go(rem - x, used + 1)

        go(amount, 0)
        assert c.coin_change(coins, amount) == (-1 if best[0] is None else best[0])


def test_seq_dp():
    rng = random.Random(3)
    t, a, b, c = (load("seq-dp", n) for n in ("template", "lc1143", "lc72", "lc718"))

    def is_sub(s, x):
        it = iter(x)
        return all(ch in it for ch in s)

    def lcs_brute(x, y):
        best = 0
        for mask in range(1 << len(x)):
            s = "".join(x[i] for i in range(len(x)) if mask >> i & 1)
            if len(s) > best and is_sub(s, y):
                best = len(s)
        return best

    def edit_brute(x, y):
        if not x:
            return len(y)
        if not y:
            return len(x)
        if x[0] == y[0]:
            return edit_brute(x[1:], y[1:])
        return 1 + min(edit_brute(x[1:], y[1:]), edit_brute(x[1:], y), edit_brute(x, y[1:]))

    for _ in range(TRIALS):
        x = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
        y = "".join(rng.choice("abc") for _ in range(rng.randint(0, 6)))
        assert t.lcs(x, y) == a.longest_common_subsequence(x, y) == lcs_brute(x, y)
        assert b.min_distance(x, y) == edit_brute(x, y)
        n1 = [rng.randint(0, 3) for _ in range(rng.randint(0, 6))]
        n2 = [rng.randint(0, 3) for _ in range(rng.randint(0, 6))]
        want = max((k for k in range(len(n1) + 1) for i in range(len(n1) - k + 1)
                    if any(n1[i:i + k] == n2[j:j + k] for j in range(len(n2) - k + 1))), default=0)
        assert c.find_length(n1, n2) == want


if __name__ == "__main__":
    tests = [test_dp_linear, test_knapsack, test_seq_dp]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
