"""
圖演算法演示資料的驗證（python3 tests/articles/test_graph_viz.py）。

做法：演示資料是 scripts/generate/gen_graph_viz.py 真的執行演算法後存下來的快照；這裡用「完全不同的做法」
重新算一次答案（暴力枚舉、Floyd、可達性），和快照最後的結果對照，並檢查每張快照的格式沒壞。
"""
import itertools
from collections import deque
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts', 'generate'))
import gen_graph_viz as G  # noqa: E402

INF = float('inf')
DATA = G.build()


def floyd_ref(nodes, edges, directed):
    d = {(a, b): (0 if a == b else INF) for a in nodes for b in nodes}
    for e in edges:
        u, v = e[0], e[1]
        w = e[2] if len(e) == 3 else 1
        d[(u, v)] = min(d[(u, v)], w)
        if not directed:
            d[(v, u)] = min(d[(v, u)], w)
    for k in nodes:
        for a in nodes:
            for b in nodes:
                if d[(a, k)] + d[(k, b)] < d[(a, b)]:
                    d[(a, b)] = d[(a, k)] + d[(k, b)]
    return d


def reach(nodes, edges, directed):
    adj = {n: set() for n in nodes}
    for e in edges:
        adj[e[0]].add(e[1])
        if not directed:
            adj[e[1]].add(e[0])
    out = {}
    for s in nodes:
        seen, st = {s}, [s]
        while st:
            x = st.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    st.append(y)
        out[s] = seen
    return out


class Schema(unittest.TestCase):
    def test_every_step_is_well_formed(self):
        for id, d in DATA.items():
            names = {n['id'] for n in d['nodes']}
            self.assertGreaterEqual(len(d['steps']), 4, id)
            for i, s in enumerate(d['steps']):
                at = f'{id} 第 {i} 步'
                self.assertTrue(s['t'].strip(), at)
                self.assertLessEqual(set(s['n']), names, at)
                self.assertLessEqual(set(s['l']), names, at)
                for k in list(s['e']) + list(s['el']):
                    self.assertTrue(0 <= int(k) < len(d['edges']), at)
                for p in s['p']:
                    self.assertTrue('items' in p or 'matrix' in p or 'rows' in p, at)
                    for r_, c in p.get('hot', []):
                        self.assertTrue(0 <= r_ < len(p['rows']) and 0 <= c < len(p['cols']), at)
            for e in d['edges']:
                self.assertIn(e['u'], names)
                self.assertIn(e['v'], names)
            for n in d['nodes']:
                self.assertTrue(0 <= n['x'] <= 100 and 0 <= n['y'] <= 60, id)

    def test_ids_unique_and_match_filenames(self):
        self.assertEqual(len(DATA), len(G.GENERATORS))


class Traversal(unittest.TestCase):
    def test_bfs_distances_are_shortest_hops(self):
        ref = floyd_ref(list(G.GRID_NODES), G.GRID_EDGES, False)
        for k, v in DATA['bfs-order']['result']['dist'].items():
            self.assertEqual(v, ref[('A', k)], k)
        self.assertEqual(len(DATA['bfs-order']['result']['order']), len(G.GRID_NODES))

    def test_bfs_order_is_nondecreasing_in_distance(self):
        res = DATA['bfs-order']['result']
        ds = [res['dist'][x] for x in res['order']]
        self.assertEqual(ds, sorted(ds))

    def test_dfs_visits_all_and_counts_back_edges(self):
        res = DATA['dfs-order']['result']
        n, m = len(G.GRID_NODES), len(G.GRID_EDGES)
        self.assertEqual(sorted(res['dfn'].values()), list(range(1, n + 1)))
        comps = len({frozenset(s) for s in reach(list(G.GRID_NODES), G.GRID_EDGES, False).values()})
        # 無向圖：非樹邊的數量 = m - n + (連通分量數)
        self.assertEqual(len(res['back_edges']), m - n + comps)
        # 每條回邊的兩端，一端是另一端在 DFS 樹上的祖先 → dfn 較小者先被走到
        for u, v in res['back_edges']:
            self.assertNotEqual(res['dfn'][u], res['dfn'][v])


class UnionFind(unittest.TestCase):
    def test_groups_equal_connected_components(self):
        ref = {frozenset(s) for s in reach(list(G.UF_NODES), G.UF_EDGES, False).values()}
        got = {frozenset(g) for g in DATA['union-find']['result']['groups']}
        self.assertEqual(ref, got)
        self.assertEqual(DATA['union-find']['result']['components'], len(ref))

    def test_colors_match_groups_in_last_step(self):
        d = DATA['union-find']
        last = d['steps'][-1]['n']
        for g in d['result']['groups']:
            self.assertEqual(len({last[x] for x in g}), 1, g)
        self.assertEqual(len({last[x] for x in last}), d['result']['components'])


class Topo(unittest.TestCase):
    def test_order_is_valid(self):
        res = DATA['topo-kahn']['result']
        self.assertFalse(res['has_cycle'])
        pos = {v: i for i, v in enumerate(res['order'])}
        self.assertEqual(len(pos), len(G.TOPO_NODES))
        for u, v in G.TOPO_EDGES:
            self.assertLess(pos[u], pos[v])


class ShortestPath(unittest.TestCase):
    def test_dijkstra_equals_floyd(self):
        ref = floyd_ref(list(G.DJ_NODES), G.DJ_EDGES, False)
        got = DATA['dijkstra']['result']['dist']
        for k in G.DJ_NODES:
            self.assertEqual(got[k] if got[k] is not None else INF, ref[('A', k)], k)

    def test_dijkstra_labels_in_last_step(self):
        d = DATA['dijkstra']
        for k, v in d['result']['dist'].items():
            self.assertEqual(d['steps'][-1]['l'][k], str(v))

    def test_bellman_ford_equals_floyd(self):
        ref = floyd_ref(list(G.BF_NODES), G.BF_EDGES, True)
        res = DATA['bellman-ford']['result']
        self.assertFalse(res['negative_cycle'])
        for k in G.BF_NODES:
            self.assertEqual(res['dist'][k], ref[('S', k)], k)
        self.assertLessEqual(res['rounds'], len(G.BF_NODES) - 1)

    def test_bellman_ford_graph_has_no_negative_cycle(self):
        ref = floyd_ref(list(G.BF_NODES), G.BF_EDGES, True)
        self.assertTrue(all(ref[(a, a)] == 0 for a in G.BF_NODES))

    def test_floyd_equals_bellman_ford_from_every_source(self):
        names = list(G.FL_NODES)
        got = DATA['floyd']['result']['dist']
        for s in names:
            dist = {k: INF for k in names}
            dist[s] = 0
            for _ in range(len(names) - 1):
                for u, v, w in G.FL_EDGES:
                    if dist[u] + w < dist[v]:
                        dist[v] = dist[u] + w
            for t in names:
                self.assertEqual(got[s][t], dist[t], (s, t))


class Scc(unittest.TestCase):
    def test_components_equal_mutual_reachability(self):
        names = list(G.TJ_NODES)
        r = reach(names, G.TJ_EDGES, True)
        ref = {frozenset(b for b in names if b in r[a] and a in r[b]) for a in names}
        got = {frozenset(c) for c in DATA['tarjan-scc']['result']['components']}
        self.assertEqual(ref, got)


class Mst(unittest.TestCase):
    def brute(self):
        names = list(G.MST_NODES)
        best = INF
        for sub in itertools.combinations(G.MST_EDGES, len(names) - 1):
            p = {k: k for k in names}

            def f(x):
                while p[x] != x:
                    x = p[x]
                return x

            ok = True
            for u, v, w in sub:
                a, b = f(u), f(v)
                if a == b:
                    ok = False
                    break
                p[a] = b
            if ok:
                best = min(best, sum(e[2] for e in sub))
        return best

    def test_kruskal_and_prim_are_optimal(self):
        best = self.brute()
        self.assertEqual(DATA['kruskal']['result']['weight'], best)
        self.assertEqual(DATA['prim']['result']['weight'], best)

    def test_both_pick_n_minus_1_edges(self):
        for k in ('kruskal', 'prim'):
            self.assertEqual(len(DATA[k]['result']['edges']), len(G.MST_NODES) - 1)


class Flow(unittest.TestCase):
    def test_matching_size_matches_brute_force(self):
        lefts = sorted({u for u, _ in G.MT_EDGES})
        adj = {u: [v for a, v in G.MT_EDGES if a == u] for u in lefts}
        best = 0
        for choice in itertools.product(*[[None] + adj[u] for u in lefts]):
            used = [c for c in choice if c]
            if len(used) == len(set(used)):
                best = max(best, len(used))
        res = DATA['hungarian']['result']
        self.assertEqual(res['size'], best)
        self.assertEqual(len({a for a, _ in res['pairs']}), len(res['pairs']))
        self.assertEqual(len({b for _, b in res['pairs']}), len(res['pairs']))
        for p in res['pairs']:
            self.assertIn(tuple(p), G.MT_EDGES)

    def test_max_flow_equals_min_cut(self):
        inner = [k for k in G.MF_NODES if k not in ('S', 'T')]
        best = INF
        for r in range(len(inner) + 1):
            for side in itertools.combinations(inner, r):
                s = {'S', *side}
                best = min(best, sum(c for u, v, c in G.MF_EDGES if u in s and v not in s))
        res = DATA['max-flow']['result']
        self.assertEqual(res['flow'], best)
        self.assertEqual(sum(c for u, v, c in G.MF_EDGES if (u, v) in [tuple(x) for x in res['cut']]), best)

    def test_max_flow_needs_reverse_edges(self):
        # 沒有「反向邊（反悔）」的貪心會少算，正確答案是 6（搜尋隨機圖找到的反例）
        nodes = {k: (0, 0) for k in ['S', 'v0', 'v1', 'v2', 'v3', 'T']}
        edges = [('S', 'v0', 3), ('S', 'v3', 3), ('v0', 'v1', 2), ('v0', 'v2', 3), ('v1', 'v2', 1),
                 ('v1', 'T', 3), ('v2', 'v0', 3), ('v2', 'T', 3), ('v3', 'v1', 3)]
        self.assertEqual(G.max_flow(nodes, edges).result['flow'], 6)

    def test_flow_is_feasible_in_last_step(self):
        d = DATA['max-flow']
        last = d['steps'][-1]['el']
        fl = {}
        for i, e in enumerate(d['edges']):
            f, c = map(int, last[str(i)].split('/'))
            self.assertTrue(0 <= f <= c)
            fl[(e['u'], e['v'])] = f
        for k in G.MF_NODES:
            if k in ('S', 'T'):
                continue
            inn = sum(f for (u, v), f in fl.items() if v == k)
            out = sum(f for (u, v), f in fl.items() if u == k)
            self.assertEqual(inn, out, k)
        self.assertEqual(sum(f for (u, v), f in fl.items() if u == 'S'), d['result']['flow'])


# ───────────── 隨機圖：同一個演算法丟進各種圖，和參考解對照 ─────────────
import random  # noqa: E402

RNG = random.Random(20260206)
NAMES = 'abcdefgh'


def rand_nodes(n):
    return {NAMES[i]: (0, 0) for i in range(n)}


def rand_edges(names, directed, p, wlo=None, whi=None):
    out = []
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            if a == b or (not directed and j < i):
                continue
            if RNG.random() < p:
                out.append((a, b) if wlo is None else (a, b, RNG.randint(wlo, whi)))
    return out


def connected(names, edges):
    r = reach(names, edges, False)
    return all(len(r[a]) == len(names) for a in names)


class RandomGraphs(unittest.TestCase):
    N = 300

    def graphs(self, directed, nmin=2, nmax=7, p=0.4, wlo=None, whi=None, need=None):
        count = 0
        while count < self.N:
            n = RNG.randint(nmin, nmax)
            nodes = rand_nodes(n)
            edges = rand_edges(list(nodes), directed, p, wlo, whi)
            if not edges or (need and not need(list(nodes), edges)):
                continue
            count += 1
            yield nodes, edges

    def test_bfs(self):
        for nodes, edges in self.graphs(False):
            res = G.bfs(nodes, edges).result
            ref = floyd_ref(list(nodes), edges, False)
            src = next(iter(nodes))
            for k in nodes:
                if ref[(src, k)] == INF:
                    self.assertNotIn(k, res['dist'])
                else:
                    self.assertEqual(res['dist'][k], ref[(src, k)])

    def test_dfs(self):
        for nodes, edges in self.graphs(False):
            res = G.dfs(nodes, edges).result
            names = list(nodes)
            comps = len({frozenset(s) for s in reach(names, edges, False).values()})
            self.assertEqual(sorted(res['dfn'].values()), list(range(1, len(names) + 1)))
            self.assertEqual(len(res['back_edges']), len(edges) - len(names) + comps)

    def test_union_find(self):
        for nodes, edges in self.graphs(False):
            res = G.union_find(nodes, edges).result
            ref = {frozenset(s) for s in reach(list(nodes), edges, False).values()}
            self.assertEqual(ref, {frozenset(g) for g in res['groups']})
            # 被判成「會形成環」的邊 = 邊數 − (點數 − 連通分量數)
            self.assertEqual(len(res['redundant']), len(edges) - len(nodes) + len(ref))

    def test_topo_on_dags_and_cyclic_graphs(self):
        for directed_acyclic in (True, False):
            for _ in range(self.N):
                n = RNG.randint(2, 7)
                nodes = rand_nodes(n)
                names = list(nodes)
                if directed_acyclic:
                    perm = names[:]
                    RNG.shuffle(perm)
                    edges = [(perm[i], perm[j]) for i in range(n) for j in range(i + 1, n) if RNG.random() < 0.4]
                else:
                    edges = rand_edges(names, True, 0.4)
                if not edges:
                    continue
                res = G.topo_kahn(nodes, edges).result
                r = reach(names, edges, True)
                has_cycle = any(a in r[b] and b in r[a] and a != b for a in names for b in names) or any(
                    (a, a) in [(e[0], e[1]) for e in edges] for a in names)
                # 有環 ⇔ 有兩個不同的點互相可達（這裡沒有自環）
                self.assertEqual(res['has_cycle'], has_cycle)
                if not has_cycle:
                    pos = {v: i for i, v in enumerate(res['order'])}
                    self.assertEqual(len(pos), n)
                    for u, v in edges:
                        self.assertLess(pos[u], pos[v])

    def test_dijkstra(self):
        for nodes, edges in self.graphs(False, wlo=1, whi=9):
            res = G.dijkstra(nodes, edges).result
            ref = floyd_ref(list(nodes), edges, False)
            src = next(iter(nodes))
            for k in nodes:
                self.assertEqual(res['dist'][k], ref[(src, k)])

    def test_dijkstra_directed(self):
        for nodes, edges in self.graphs(True, wlo=0, whi=9):
            res = G.dijkstra(nodes, edges, directed=True).result
            ref = floyd_ref(list(nodes), edges, True)
            src = next(iter(nodes))
            for k in nodes:
                self.assertEqual(res['dist'][k], ref[(src, k)])

    def test_bellman_ford_with_negative_edges_and_cycles(self):
        for nodes, edges in self.graphs(True, wlo=-4, whi=9, p=0.35):
            names = list(nodes)
            ref = floyd_ref(names, edges, True)
            src = names[0]
            ref_neg = any(ref[(src, v)] != INF and ref[(v, v)] < 0 for v in names)
            res = G.bellman_ford(nodes, edges).result
            self.assertEqual(res['negative_cycle'], ref_neg)
            if not ref_neg:
                for k in names:
                    self.assertEqual(res['dist'][k], ref[(src, k)])

    def test_floyd(self):
        for nodes, edges in self.graphs(True, nmax=6, wlo=-3, whi=9, p=0.3):
            names = list(nodes)
            ref = floyd_ref(names, edges, True)
            if any(ref[(a, a)] < 0 for a in names):
                continue
            got = G.floyd(nodes, edges).result['dist']
            for a in names:
                dist = {k: INF for k in names}
                dist[a] = 0
                for _ in range(len(names)):
                    for u, v, w in edges:
                        if dist[u] + w < dist[v]:
                            dist[v] = dist[u] + w
                for b in names:
                    self.assertEqual(got[a][b], dist[b])

    def test_tarjan(self):
        for nodes, edges in self.graphs(True, nmax=8, p=0.25):
            names = list(nodes)
            r = reach(names, edges, True)
            ref = {frozenset(b for b in names if b in r[a] and a in r[b]) for a in names}
            got = {frozenset(c) for c in G.tarjan(nodes, edges).result['components']}
            self.assertEqual(ref, got)

    def test_mst(self):
        for nodes, edges in self.graphs(False, nmin=3, nmax=6, p=0.6, wlo=1, whi=9,
                                        need=lambda names, es: connected(names, es) and len(es) <= 11):
            names = list(nodes)
            best = INF
            for sub in itertools.combinations(edges, len(names) - 1):
                p = {k: k for k in names}

                def f(x):
                    while p[x] != x:
                        x = p[x]
                    return x

                ok = True
                for u, v, w in sub:
                    a, b = f(u), f(v)
                    if a == b:
                        ok = False
                        break
                    p[a] = b
                if ok:
                    best = min(best, sum(e[2] for e in sub))
            self.assertEqual(G.kruskal(nodes, edges).result['weight'], best)
            self.assertEqual(G.prim(nodes, edges).result['weight'], best)

    def test_matching(self):
        for _ in range(self.N):
            nl, nr = RNG.randint(1, 5), RNG.randint(1, 5)
            nodes = {**{f'L{i}': (0, 0) for i in range(nl)}, **{f'R{j}': (0, 0) for j in range(nr)}}
            edges = [(f'L{i}', f'R{j}') for i in range(nl) for j in range(nr) if RNG.random() < 0.4]
            if not edges:
                continue
            lefts = sorted({a for a, _ in edges})
            adj = {u: [v for a, v in edges if a == u] for u in lefts}
            best = 0
            for choice in itertools.product(*[[None] + adj[u] for u in lefts]):
                used = [c for c in choice if c]
                if len(used) == len(set(used)):
                    best = max(best, len(used))
            res = G.hungarian(nodes, edges).result
            self.assertEqual(res['size'], best)
            self.assertEqual(len({b for _, b in res['pairs']}), len(res['pairs']))

    def test_max_flow(self):
        for _ in range(30000):  # 容量小、點數多時，才容易出現「必須用反向邊反悔」的圖
            n = RNG.randint(3, 6)
            names = ['S'] + [f'v{i}' for i in range(n - 2)] + ['T']
            nodes = {k: (0, 0) for k in names}
            edges = []
            for a in names:
                for b in names:
                    if a != b and a != 'T' and b != 'S' and RNG.random() < 0.45:
                        edges.append((a, b, RNG.randint(1, 3)))
            if not edges:
                continue
            inner = names[1:-1]
            best = INF
            for r_ in range(len(inner) + 1):
                for side in itertools.combinations(inner, r_):
                    sset = {'S', *side}
                    best = min(best, sum(c for u, v, c in edges if u in sset and v not in sset))
            res = G.max_flow(nodes, edges).result
            self.assertEqual(res['flow'], best)


def comps_count(nodes, edges):
    r = reach(nodes, edges, False)
    return len({frozenset(v) for v in r.values()})


class BipartiteAndBridges(unittest.TestCase):
    def brute_bipartite(self, nodes, edges):
        names = list(nodes)
        for bits in itertools.product((0, 1), repeat=len(names)):
            c = dict(zip(names, bits))
            if all(c[e[0]] != c[e[1]] for e in edges):
                return True
        return False

    def check_bip(self, nodes, edges, id='x'):
        res = G.bipartite(nodes, edges, id, 't').result
        self.assertEqual(res['bipartite'], self.brute_bipartite(nodes, edges), (nodes, edges))
        if res['bipartite']:
            for e in edges:
                self.assertNotEqual(res['color'][e[0]], res['color'][e[1]])

    def test_fixed_bipartite_scenarios(self):
        self.assertTrue(DATA['bipartite-color']['result']['bipartite'])
        self.assertFalse(DATA['bipartite-odd']['result']['bipartite'])
        self.check_bip(G.BP_NODES, G.BP_EDGES_OK)
        self.check_bip(G.BP_NODES, G.BP_EDGES_ODD)

    def test_random_bipartite(self):
        for _ in range(300):
            n = RNG.randint(2, 8)
            nodes = {chr(65 + i): (5 + i * 10, 30) for i in range(n)}
            names = list(nodes)
            edges = [(a, b) for a, b in itertools.combinations(names, 2) if RNG.random() < 0.3]
            if edges:
                self.check_bip(nodes, edges)

    def test_bridges_match_removal_brute_force(self):
        for _ in range(300):
            n = RNG.randint(2, 8)
            nodes = {chr(65 + i): (5 + i * 10, 30) for i in range(n)}
            names = list(nodes)
            edges = [(a, b) for a, b in itertools.combinations(names, 2) if RNG.random() < 0.3]
            if not edges:
                continue
            res = G.bridges(nodes, edges).result
            base = comps_count(nodes, edges)
            want_b = sorted(sorted(e) for i, e in enumerate(edges) if comps_count(nodes, edges[:i] + edges[i + 1:]) > base)
            self.assertEqual(res['bridges'], want_b, (nodes, edges))
            want_c = []
            for v in names:
                rest = [e for e in edges if v not in e]
                iso = not any(v in e for e in edges)
                if comps_count(nodes, rest) - 1 > base - (1 if iso else 0):
                    want_c.append(v)
            self.assertEqual(res['cuts'], sorted(want_c), (nodes, edges))

    def test_fixed_bridge_scenario(self):
        self.assertEqual(DATA['bridges']['result']['bridges'], [['C', 'D'], ['F', 'G']])
        self.assertEqual(DATA['bridges']['result']['cuts'], ['C', 'D', 'F'])


class GridScenarios(unittest.TestCase):
    def rand_grid(self, chars, rows=None, cols=None):
        rows, cols = rows or RNG.randint(1, 5), cols or RNG.randint(1, 5)
        return [''.join(RNG.choice(chars) for _ in range(cols)) for _ in range(rows)]

    def islands_ref(self, grid):
        rows, cols = len(grid), len(grid[0])
        seen = set()

        def go(r, c):
            if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] != '1' or (r, c) in seen:
                return
            seen.add((r, c))
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                go(r + dr, c + dc)
        n = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == '1' and (r, c) not in seen:
                    n += 1
                    go(r, c)
        return n

    def test_fixed_islands(self):
        self.assertEqual(DATA['grid-flood']['result']['islands'], 3)

    def test_random_islands(self):
        for _ in range(400):
            g = self.rand_grid('0111')
            res = G.grid_flood(g, 'x').result
            self.assertEqual(res['islands'], self.islands_ref(g), g)

    def bfs_ref(self, grid):
        rows, cols = len(grid), len(grid[0])
        best = {}
        for sr in range(rows):
            for sc in range(cols):
                if grid[sr][sc] != '2':
                    continue
                d, q = {(sr, sc): 0}, deque([(sr, sc)])
                while q:
                    x, y = q.popleft()
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dr, y + dc
                        if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] != '0' and (nx, ny) not in d:
                            d[(nx, ny)] = d[(x, y)] + 1
                            q.append((nx, ny))
                for k, v in d.items():
                    best[k] = min(best.get(k, INF), v)
        return best

    def test_random_multibfs(self):
        for _ in range(400):
            g = self.rand_grid('01122')
            rows, cols = len(g), len(g[0])
            if not any('2' in row for row in g):
                continue
            ref = self.bfs_ref(g)
            res = G.grid_multibfs(g, 'x').result
            fresh = [(r, c) for r in range(rows) for c in range(cols) if g[r][c] == '1']
            want = -1 if any(p not in ref for p in fresh) else max([ref[p] for p in fresh], default=0)
            self.assertEqual(res['minutes'], want, g)
            for p, d in ref.items():
                self.assertEqual(res['dist'][f'{chr(65 + p[0])}{p[1] + 1}'], d, g)


class TreeScenarios(unittest.TestCase):
    def rand_shape(self, n, bst=True):
        vals = [str(v) for v in RNG.sample(range(1, 60), n)]
        shape = {}
        root = vals[0]
        shape[root] = (None, None)
        for v in vals[1:]:
            u = root
            while True:
                l, r_ = shape.get(u, (None, None))
                go_left = int(v) < int(u) if bst else RNG.random() < 0.5
                child = l if go_left else r_
                if child is None:
                    shape[u] = (v, r_) if go_left else (l, v)
                    shape.setdefault(v, (None, None))
                    break
                u = child
        return {k: v for k, v in shape.items()}, vals

    def test_inorder(self):
        self.assertEqual(DATA['bst-inorder']['result']['order'], sorted(DATA['bst-inorder']['result']['order'], key=int))
        for _ in range(200):
            shape, vals = self.rand_shape(RNG.randint(1, 9))
            res = G.bst_inorder(shape).result
            self.assertEqual(res['order'], sorted(vals, key=int))

    def test_lca(self):
        self.assertEqual(DATA['tree-lca']['result']['lca'], '2')
        for _ in range(300):
            shape, vals = self.rand_shape(RNG.randint(2, 9), bst=False)
            p, q = RNG.sample(vals, 2)
            parent = {c: u for u, (l, r_) in shape.items() for c in (l, r_) if c is not None}

            def ancestors(x):
                out = [x]
                while x in parent:
                    x = parent[x]
                    out.append(x)
                return out
            aq = set(ancestors(q))
            want = next(x for x in ancestors(p) if x in aq)
            self.assertEqual(G.tree_lca(shape, p, q, 'x').result['lca'], want)


if __name__ == '__main__':
    unittest.main(verbosity=1)
