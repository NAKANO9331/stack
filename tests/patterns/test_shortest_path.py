"""最短路徑範例的正確性測試：隨機小測資對照暴力解（反覆鬆弛、窮舉路徑）。

執行：python3 tests/patterns/test_shortest_path.py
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



INF = float("inf")


def apsp(n, edges, directed=True):
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for _ in range(n):                            # 暴力：反覆鬆弛 n 次（Bellman-Ford 式）
        for u, v, w in edges:
            for a, b in ((u, v), (v, u)) if not directed else ((u, v),):
                for s in range(n):
                    if d[s][a] + w < d[s][b]:
                        d[s][b] = d[s][a] + w
    return d


def rand_graph(rng, n, directed, wmax=6, m=None):
    m = m if m is not None else rng.randint(0, n * 2)
    return [(rng.randrange(n), rng.randrange(n), rng.randint(1, wmax)) for _ in range(m)]


def test_dijkstra():
    rng = random.Random(1)
    t, a, b, c = (load("dijkstra", n) for n in ("template", "lc743", "lc1514", "lc1976"))
    for _ in range(300):
        n = rng.randint(1, 6)
        edges = rand_graph(rng, n, True)
        src = rng.randrange(n)
        assert t.dijkstra(n, edges, src) == apsp(n, edges)[src]
        times = [[u + 1, v + 1, w] for u, v, w in edges]
        want = max(apsp(n, edges)[src])
        assert a.network_delay_time(times, n, src + 1) == (-1 if want == INF else want)
        und = [(u, v, w) for u, v, w in edges if u != v]
        probs = [round(rng.uniform(0.1, 0.9), 2) for _ in und]
        s, e = rng.randrange(n), rng.randrange(n)
        best = {s: 1.0}
        for _ in range(n):
            for (u, v, _w), p in zip(und, probs):
                for x, y in ((u, v), (v, u)):
                    if x in best and best[x] * p > best.get(y, 0):
                        best[y] = best[x] * p
        assert abs(b.max_probability(n, [[u, v] for u, v, _ in und], probs, s, e) - best.get(e, 0.0)) < 1e-9
        roads = [[u, v, w] for u, v, w in und]
        dist = apsp(n, und, directed=False)
        target = dist[0][n - 1]
        cnt = 0

        def dfs(u, seen, total):
            nonlocal cnt
            if total > target:
                return
            if u == n - 1:
                cnt += total == target
                return
            for x, y, w in und:
                for p, q in ((x, y), (y, x)):
                    if p == u and q not in seen:
                        dfs(q, seen | {q}, total + w)
        if target < INF:
            dfs(0, {0}, 0)
        want = cnt % (10 ** 9 + 7) if n > 1 else 1
        if target < INF:
            assert c.count_paths(n, roads) == want, (n, roads)


def test_bellman():
    rng = random.Random(2)
    t, a, b = (load("bellman-ford", n) for n in ("template", "lc787", "lc1928"))
    for _ in range(300):
        n = rng.randint(2, 5)
        fl = [(u, v, w) for u, v, w in rand_graph(rng, n, True, 9) if u != v]
        src, dst, k = rng.randrange(n), rng.randrange(n), rng.randint(0, 3)
        best = [INF]

        def dfs(u, edges_used, cost):
            if u == dst:
                best[0] = min(best[0], cost)
            if edges_used == k + 1:
                return
            for x, y, w in fl:
                if x == u:
                    dfs(y, edges_used + 1, cost + w)
        dfs(src, 0, 0)
        want = -1 if best[0] == INF else best[0]
        assert t.find_cheapest_price(n, [list(f) for f in fl], src, dst, k) == a.find_cheapest_price(n, [list(f) for f in fl], src, dst, k) == want
        m = rng.randint(2, 5)
        und = [(u, v, w) for u, v, w in rand_graph(rng, m, False, 4) if u != v]
        fees = [rng.randint(1, 6) for _ in range(m)]
        max_t = rng.randint(1, 9)
        best = [INF]

        def go(u, tm, cost):
            if u == m - 1:
                best[0] = min(best[0], cost)
            for x, y, w in und:
                for p, q in ((x, y), (y, x)):
                    if p == u and tm + w <= max_t:
                        go(q, tm + w, cost + fees[q])
        go(0, 0, fees[0])
        assert b.min_cost(max_t, [list(e) for e in und], fees) == (-1 if best[0] == INF else best[0])


def test_floyd():
    rng = random.Random(3)
    t, a, b, c = (load("floyd", n) for n in ("template", "lc1334", "lc1462", "lc2976"))
    for _ in range(300):
        n = rng.randint(1, 6)
        edges = rand_graph(rng, n, True)
        assert t.floyd(n, edges) == apsp(n, edges)
        und = [(u, v, w) for u, v, w in edges if u != v]
        thr = rng.randint(1, 10)
        d = apsp(n, und, directed=False)
        counts = [sum(1 for j in range(n) if j != i and d[i][j] <= thr) for i in range(n)]
        want = max(i for i in range(n) if counts[i] == min(counts))
        assert a.find_the_city(n, [list(e) for e in und], thr) == want
        pre = list({(x, y) for x, y, _ in edges if x != y})
        closure = set(pre)
        while True:
            more = {(x, z) for x, y in closure for y2, z in closure if y == y2} - closure
            if not more:
                break
            closure |= more
        qs = [(rng.randrange(n), rng.randrange(n)) for _ in range(5)]
        assert b.check_if_prerequisite(n, [list(p) for p in pre], [list(q) for q in qs]) == [q in closure for q in qs]
        orig = [rng.choice("abc") for _ in range(4)]
        chg = [rng.choice("abc") for _ in range(4)]
        cost = [rng.randint(1, 5) for _ in range(4)]
        src = "".join(rng.choice("abc") for _ in range(4))
        tgt = "".join(rng.choice("abc") for _ in range(4))
        dd = apsp(26, [(ord(x) - 97, ord(y) - 97, w) for x, y, w in zip(orig, chg, cost)])
        tot = 0
        ok = True
        for x, y in zip(src, tgt):
            v = dd[ord(x) - 97][ord(y) - 97]
            if v == INF:
                ok = False
                break
            tot += v
        assert c.minimum_cost(src, tgt, orig, chg, cost) == (tot if ok else -1)


if __name__ == "__main__":
    tests = [test_dijkstra, test_bellman, test_floyd]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
