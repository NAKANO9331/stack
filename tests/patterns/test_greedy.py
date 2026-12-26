"""貪心範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_greedy.py
"""
import importlib.util
import random
from itertools import combinations, permutations
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "code"
TRIALS = 400


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_sort_match():
    rng = random.Random(1)
    t, a, b, c = (load("sort-match", n) for n in ("template", "lc455", "lc2410", "lc2037"))

    def match_brute(need, have):
        best = 0
        k = min(len(need), len(have))
        for r in range(k + 1):
            for ch in combinations(range(len(need)), r):
                for ps in permutations(range(len(have)), r):
                    if all(need[i] <= have[p] for i, p in zip(ch, ps)):
                        best = max(best, r)
        return best

    for _ in range(300):
        g = [rng.randint(1, 6) for _ in range(rng.randint(0, 5))]
        s = [rng.randint(1, 6) for _ in range(rng.randint(0, 5))]
        want = match_brute(g, s)
        assert t.find_content_children(g, s) == a.find_content_children(g, s) == want
        assert b.match_players_and_trainers(g, s) == want
        n = rng.randint(1, 6)
        seats = [rng.randint(1, 9) for _ in range(n)]
        studs = [rng.randint(1, 9) for _ in range(n)]
        assert c.min_moves_to_seat(seats, studs) == min(sum(abs(x - y) for x, y in zip(seats, p)) for p in permutations(studs))


def test_greedy_interval():
    rng = random.Random(2)
    t, a, b, c = (load("greedy-interval", n) for n in ("template", "lc435", "lc452", "lc646"))

    def max_keep(iv, strict):
        best = 0
        for mask in range(1 << len(iv)):
            ch = sorted((iv[i] for i in range(len(iv)) if mask >> i & 1), key=lambda x: (x[0], x[1]))
            ok = all((ch[k][1] < ch[k + 1][0]) if strict else (ch[k][1] <= ch[k + 1][0]) for k in range(len(ch) - 1))
            if ok:
                best = max(best, len(ch))
        return best

    for _ in range(300):
        iv = []
        for _ in range(rng.randint(1, 7)):
            s = rng.randint(0, 8)
            iv.append([s, s + rng.randint(1, 4)])
        want = len(iv) - max_keep(iv, False)
        assert t.erase_overlap_intervals([list(x) for x in iv]) == a.erase_overlap_intervals([list(x) for x in iv]) == want
        assert c.find_longest_chain([list(x) for x in iv]) == max_keep(iv, True)
        # LC 452：氣球；箭射在座標 x，射爆所有 s <= x <= e 的氣球
        xs = sorted({v for s, e in iv for v in (s, e)})
        best = len(iv)
        for r in range(1, len(iv) + 1):
            for arrows in combinations(xs, r):
                if all(any(s <= x <= e for x in arrows) for s, e in iv):
                    best = min(best, r)
            if best <= r:
                break
        assert b.find_min_arrow_shots([list(x) for x in iv]) == best


def test_greedy_reach():
    rng = random.Random(3)
    t, a, b, c = (load("greedy-reach", n) for n in ("template", "lc55", "lc45", "lc134"))

    def reach_set(nums):
        seen, st = {0}, [0]
        while st:
            i = st.pop()
            for j in range(i + 1, min(len(nums) - 1, i + nums[i]) + 1):
                if j not in seen:
                    seen.add(j)
                    st.append(j)
        return seen

    def min_jumps(nums):
        n = len(nums)
        dist = {0: 0}
        q = [0]
        for i in q:
            for j in range(i + 1, min(n - 1, i + nums[i]) + 1):
                if j not in dist:
                    dist[j] = dist[i] + 1
                    q.append(j)
        return dist.get(n - 1)

    for _ in range(400):
        nums = [rng.randint(0, 4) for _ in range(rng.randint(1, 8))]
        ok = (len(nums) - 1) in reach_set(nums)
        assert t.can_jump(nums) == a.can_jump(nums) == ok
        if ok:
            assert b.jump(nums) == min_jumps(nums)
        n = rng.randint(1, 6)
        gas = [rng.randint(0, 6) for _ in range(n)]
        cost = [rng.randint(0, 6) for _ in range(n)]
        want = -1
        for st in range(n):
            tank = 0
            for k in range(n):
                i = (st + k) % n
                tank += gas[i] - cost[i]
                if tank < 0:
                    break
            else:
                want = st
                break
        assert c.can_complete_circuit(gas, cost) == want


if __name__ == "__main__":
    tests = [test_sort_match, test_greedy_interval, test_greedy_reach]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
