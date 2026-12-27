"""並查集範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_union_find.py
"""
import importlib.util
import random
from collections import Counter
from itertools import product
from pathlib import Path

CODE = Path(__file__).resolve().parents[2] / "src" / "data" / "patterns" / "code"
TRIALS = 400


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def components(n, edges):
    seen, cnt = set(), 0
    adj = {i: [] for i in range(n)}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    for i in range(n):
        if i not in seen:
            cnt += 1
            st = [i]
            seen.add(i)
            while st:
                u = st.pop()
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v)
                        st.append(v)
    return cnt


def comp_sizes(n, edges):
    lab = list(range(n))
    for _ in range(n):
        for a, b in edges:
            m = min(lab[a], lab[b])
            lab[a] = lab[b] = m
    return Counter(lab)


def test_uf_count():
    rng = random.Random(4)
    t, a, b, c = (load("uf-count", n) for n in ("template", "lc547", "lc684", "lc1319"))
    for _ in range(TRIALS):
        n = rng.randint(1, 8)
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 9))]
        assert t.count_components(n, edges) == components(n, edges)
        mat = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
        for x, y in edges:
            mat[x][y] = mat[y][x] = 1
        assert a.find_circle_num(mat) == components(n, edges)
        need = components(n, edges) - 1
        want = need if len(edges) >= n - 1 else -1
        assert c.make_connected(n, edges) == want
        # LC 684：樹加一條邊
        m = rng.randint(2, 8)
        tree = [(rng.randrange(i), i) for i in range(1, m)]
        extra = tuple(rng.sample(range(m), 2))
        allv = [[x + 1, y + 1] for x, y in tree + [extra]]
        rng.shuffle(allv)
        res = b.find_redundant_connection(allv)
        assert res in allv
        rest = list(allv)
        rest.remove(res)                      # 只拿掉一份（可能有重複的邊）
        assert components(m, [(x - 1, y - 1) for x, y in rest]) == 1


def test_uf_group():
    rng = random.Random(5)
    t, a, b, c = (load("uf-group", n) for n in ("template", "lc1202", "lc990", "lc1061"))
    for _ in range(TRIALS):
        n = rng.randint(1, 7)
        s = "".join(rng.choice("abcd") for _ in range(n))
        pairs = [[rng.randrange(n), rng.randrange(n)] for _ in range(rng.randint(0, 5))]
        # 暴力：反覆交換直到找不到更小的字串（BFS 全部可達字串）
        seen, st = {s}, [s]
        while st:
            u = st.pop()
            for x, y in pairs:
                l = list(u)
                l[x], l[y] = l[y], l[x]
                v = "".join(l)
                if v not in seen:
                    seen.add(v)
                    st.append(v)
        want = min(seen)
        assert t.smallest_string_with_swaps(s, pairs) == want == a.smallest_string_with_swaps(s, pairs)
        # LC 990：列舉所有「變數 → 數值」的指派
        eq = ["%s%s=%s" % (rng.choice("abc"), rng.choice("=!"), rng.choice("abc")) for _ in range(rng.randint(1, 5))]
        eq = [e[0] + e[1] + "=" + e[3] if e[1] == "=" else e[0] + "!=" + e[3] for e in eq]
        eq = [x if x[1] == "=" else x for x in eq]
        ok = False
        for vals in product(range(3), repeat=3):
            m = dict(zip("abc", vals))
            if all((m[e[0]] == m[e[3]]) == (e[1] == "=") for e in eq):
                ok = True
                break
        assert b.equations_possible(eq) == ok, eq
        # LC 1061
        L = rng.randint(1, 5)
        s1 = "".join(rng.choice("abcde") for _ in range(L))
        s2 = "".join(rng.choice("abcde") for _ in range(L))
        base = "".join(rng.choice("abcde") for _ in range(6))
        lab = {ch: ch for ch in "abcdefghijklmnopqrstuvwxyz"}
        for _ in range(30):
            for x, y in zip(s1, s2):
                m = min(lab[x], lab[y])
                lab[x] = lab[y] = m
                for ch in lab:
                    if lab[ch] in (lab[x], lab[y]) and lab[ch] != m:
                        lab[ch] = m
        assert c.smallest_equivalent_string(s1, s2, base) == "".join(lab[ch] for ch in base)


def test_uf_size():
    rng = random.Random(6)
    t, a, b, c = (load("uf-size", n) for n in ("template", "lc1627", "lc947", "lc952"))
    for _ in range(TRIALS):
        n = rng.randint(1, 8)
        edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 9))]
        assert t.largest_component(n, edges) == max(comp_sizes(n, edges).values())
        from math import gcd
        N, th = rng.randint(2, 12), rng.randint(0, 5)
        qs = [(rng.randint(1, N), rng.randint(1, N)) for _ in range(5)]
        e = [(i, j) for i in range(1, N + 1) for j in range(i + 1, N + 1) if gcd(i, j) > th]
        lab = list(range(N + 1))
        for _ in range(N):
            for x, y in e:
                m = min(lab[x], lab[y])
                lab[x] = lab[y] = m
        assert a.are_connected(N, th, qs) == [lab[x] == lab[y] for x, y in qs]
        stones = list({(rng.randrange(4), rng.randrange(4)) for _ in range(rng.randint(1, 7))})
        # 暴力：連通分量 = 同行或同列的石頭圖
        idx = list(range(len(stones)))
        e = [(i, j) for i in idx for j in idx if i < j and (stones[i][0] == stones[j][0] or stones[i][1] == stones[j][1])]
        assert b.remove_stones([list(x) for x in stones]) == len(stones) - components(len(stones), e)
        arr = list({rng.randint(2, 30) for _ in range(rng.randint(1, 8))})
        from math import gcd
        e = [(i, j) for i in range(len(arr)) for j in range(i + 1, len(arr)) if gcd(arr[i], arr[j]) > 1]
        assert c.largest_component_size(arr) == max(comp_sizes(len(arr), e).values())



if __name__ == "__main__":
    tests = [test_uf_count, test_uf_group, test_uf_size]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
