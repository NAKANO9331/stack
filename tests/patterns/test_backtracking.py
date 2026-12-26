"""回溯範例的正確性測試：對照暴力解與已知答案。

執行：python3 tests/patterns/test_backtracking.py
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



def test_subset():
    rng = random.Random(1)
    t, a, b, c = (load("bt-subset", n) for n in ("template", "lc78", "lc77", "lc39"))
    for _ in range(200):
        nums = rng.sample(range(-3, 8), rng.randint(0, 6))
        want = sorted(sorted(s) for r in range(len(nums) + 1) for s in combinations(nums, r))
        for fn in (t.subsets, a.subsets):
            got = fn(nums)
            assert len(got) == len(set(map(tuple, got))) == 2 ** len(nums)
            assert sorted(sorted(x) for x in got) == want
        n = rng.randint(1, 7)
        k = rng.randint(1, n)
        assert sorted(b.combine(n, k)) == sorted(list(x) for x in combinations(range(1, n + 1), k))
        cands = rng.sample(range(1, 8), rng.randint(1, 4))
        target = rng.randint(1, 12)
        want = set()

        def gen(i, remain, cur):
            if remain == 0:
                want.add(tuple(cur))
                return
            if i == len(cands) or remain < 0:
                return
            gen(i + 1, remain, cur)
            gen(i, remain - cands[i], cur + [cands[i]])
        cs = sorted(cands)
        cands[:] = cs
        gen(0, target, [])
        got = c.combination_sum(cands, target)
        assert sorted(tuple(sorted(x)) for x in got) == sorted(tuple(sorted(x)) for x in want)
        assert len(got) == len(want)


def test_permutation():
    rng = random.Random(2)
    t, a, b, c = (load("bt-permutation", n) for n in ("template", "lc46", "lc47", "lc1079"))
    for _ in range(200):
        nums = rng.sample(range(0, 9), rng.randint(0, 5))
        want = sorted(list(p) for p in permutations(nums))
        assert sorted(t.permutations(nums)) == want == sorted(a.permute(nums))
        dup = [rng.randint(0, 2) for _ in range(rng.randint(1, 6))]
        want = sorted(set(permutations(dup)))
        got = b.permute_unique(dup)
        assert sorted(tuple(x) for x in got) == want and len(got) == len(want)
        tiles = "".join(rng.choice("ABC") for _ in range(rng.randint(1, 6)))
        seqs = {p for r in range(1, len(tiles) + 1) for p in permutations(tiles, r)}
        assert c.num_tile_possibilities(tiles) == len(seqs)


def test_constraint():
    rng = random.Random(3)
    t, a, b, c = (load("bt-constraint", n) for n in ("template", "lc51", "lc22", "lc79"))
    known = {1: 1, 2: 0, 3: 0, 4: 2, 5: 10, 6: 4, 7: 40}
    for n, v in known.items():
        assert t.total_n_queens(n) == v
        boards = a.solve_n_queens(n)
        assert len(boards) == v
        for bd in boards:
            qs = [row.index("Q") for row in bd]
            assert all(row.count("Q") == 1 for row in bd) and len(set(qs)) == n
            assert all(abs(qs[i] - qs[j]) != j - i for i in range(n) for j in range(i + 1, n))
    for n in range(1, 7):
        want = []
        for bits in product("()", repeat=2 * n):
            bal = 0
            ok = True
            for ch in bits:
                bal += 1 if ch == "(" else -1
                if bal < 0:
                    ok = False
                    break
            if ok and bal == 0:
                want.append("".join(bits))
        assert sorted(b.generate_parenthesis(n)) == sorted(want)
    for _ in range(300):
        m, n = rng.randint(1, 3), rng.randint(1, 3)
        board = [[rng.choice("ABC") for _ in range(n)] for _ in range(m)]
        word = "".join(rng.choice("ABC") for _ in range(rng.randint(1, 5)))

        def paths(path):
            if len(path) == len(word):
                yield path
                return
            i, j = path[-1]
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (i + di, j + dj)
                if 0 <= p[0] < m and 0 <= p[1] < n and p not in path:
                    yield from paths(path + [p])
        want = any("".join(board[i][j] for i, j in p) == word for s in product(range(m), range(n)) for p in paths([s]))
        copy = [row[:] for row in board]
        assert c.exist(copy, word) == want and copy == board


if __name__ == "__main__":
    tests = [test_subset, test_permutation, test_constraint]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
