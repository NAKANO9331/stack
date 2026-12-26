"""圖遍歷範例的正確性測試：隨機小測資對照暴力解。

執行：python3 tests/patterns/test_graph_search.py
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



def components(grid, target):
    m, n = len(grid), len(grid[0])
    seen, sizes, touches = set(), [], []
    for i in range(m):
        for j in range(n):
            if grid[i][j] == target and (i, j) not in seen:
                st, size, border = [(i, j)], 0, False
                seen.add((i, j))
                while st:
                    x, y = st.pop()
                    size += 1
                    border = border or x in (0, m - 1) or y in (0, n - 1)
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        p = (x + dx, y + dy)
                        if 0 <= p[0] < m and 0 <= p[1] < n and grid[p[0]][p[1]] == target and p not in seen:
                            seen.add(p)
                            st.append(p)
                sizes.append(size)
                touches.append(border)
    return sizes, touches


def test_grid_dfs():
    rng = random.Random(1)
    t, a, b, c = (load("grid-dfs", n) for n in ("template", "lc200", "lc695", "lc1020"))
    for _ in range(300):
        m, n = rng.randint(1, 5), rng.randint(1, 5)
        g = [[rng.randint(0, 1) for _ in range(n)] for _ in range(m)]
        gs = [[str(v) for v in row] for row in g]
        keep = [row[:] for row in gs]
        sizes, touches = components(g, 1)
        assert t.num_islands(gs) == a.num_islands(gs) == len(sizes)
        assert gs == keep
        assert b.max_area_of_island(g) == max(sizes, default=0)
        assert c.num_enclaves(g) == sum(s for s, tb in zip(sizes, touches) if not tb)


def test_bfs():
    rng = random.Random(2)
    t, a, b, c = (load("bfs-shortest", n) for n in ("template", "lc1091", "lc994", "lc542"))
    for _ in range(300):
        n = rng.randint(1, 5)
        g = [[1 if rng.random() < 0.3 else 0 for _ in range(n)] for _ in range(n)]
        # 暴力：Bellman-Ford 式反覆鬆弛
        INF = 10 ** 9
        d = [[INF] * n for _ in range(n)]
        if not g[0][0]:
            d[0][0] = 1
        for _ in range(n * n):
            for i in range(n):
                for j in range(n):
                    if g[i][j]:
                        continue
                    for di in (-1, 0, 1):
                        for dj in (-1, 0, 1):
                            x, y = i + di, j + dj
                            if 0 <= x < n and 0 <= y < n and d[x][y] + 1 < d[i][j]:
                                d[i][j] = d[x][y] + 1
        want = d[n - 1][n - 1] if d[n - 1][n - 1] < INF else -1
        if g[n - 1][n - 1]:
            want = -1
        assert t.shortest_path_binary_matrix(g) == a.shortest_path_binary_matrix(g) == want
        m, k = rng.randint(1, 4), rng.randint(1, 4)
        og = [[rng.choice([0, 1, 1, 2]) for _ in range(k)] for _ in range(m)]
        cur = [row[:] for row in og]
        minutes = 0
        while True:
            new = [row[:] for row in cur]
            changed = False
            for i in range(m):
                for j in range(k):
                    if cur[i][j] == 1 and any(0 <= i + x < m and 0 <= j + y < k and cur[i + x][j + y] == 2 for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        new[i][j] = 2
                        changed = True
            if not changed:
                break
            cur = new
            minutes += 1
        want = -1 if any(1 in row for row in cur) else minutes
        assert b.oranges_rotting(og) == want
        mat = [[rng.randint(0, 1) for _ in range(k)] for _ in range(m)]
        if any(0 in row for row in mat):
            zeros = [(i, j) for i in range(m) for j in range(k) if mat[i][j] == 0]
            want = [[min(abs(i - x) + abs(j - y) for x, y in zeros) for j in range(k)] for i in range(m)]
            assert c.update_matrix(mat) == want


def test_topo():
    rng = random.Random(3)
    t, a, b, c = (load("topo-sort", n) for n in ("template", "lc210", "lc207", "lc1136"))
    for _ in range(300):
        n = rng.randint(1, 6)
        edges = list({(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 8))})
        edges = [(x, y) for x, y in edges if x != y]
        feasible = any(all(pos[x] > pos[y] for x, y in edges) for pos in (dict(zip(p, range(n))) for p in permutations(range(n))))
        order = t.find_order(n, [list(e) for e in edges])
        assert (len(order) == n) == feasible and a.find_order(n, [list(e) for e in edges]) == order
        assert b.can_finish(n, [list(e) for e in edges]) == feasible
        if feasible:
            pos = {v: i for i, v in enumerate(order)}
            assert sorted(order) == list(range(n)) and all(pos[y] < pos[x] for x, y in edges)
        rel = [[x + 1, y + 1] for x, y in edges]      # x 是 y 的先修（1 開始）
        memo = {}

        def depth(u):
            if u not in memo:
                memo[u] = 1 + max([depth(x) for x, y in rel if y == u] or [0])
            return memo[u]
        want = max(depth(u) for u in range(1, n + 1)) if feasible else -1
        assert c.minimum_semesters(n, [[y, x] for x, y in edges] if False else rel) == want


if __name__ == "__main__":
    tests = [test_grid_dfs, test_bfs, test_topo]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
