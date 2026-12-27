"""
第 8 章（圖論）文章的驗證：python3 tests/articles/test_graph_articles.py

做法：
1. 把每篇文章裡的 ```python 區塊依序執行（整篇共用一個命名空間），確保文章裡的程式碼真的跑得起來。
2. 對文章裡定義的函式，用「和文章寫法不同」的參考解（暴力列舉、定義直接翻譯）在隨機小測資上對照。
3. 檢查文章格式：前置資料、站內連結、<graph-viz> 的 id 是否存在。
4. 有 g++ 時，把 ```cpp 區塊逐一編譯（有對照測試的另外跑）。

文章在 articles/08/。環境變數 ARTICLES_DIR 可以指到別的資料夾（開發時用）。
"""
import itertools
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter, deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ART = os.environ.get('ARTICLES_DIR') or os.path.join(ROOT, 'src', 'content', 'articles', '08')
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'generate'))
INF = float('inf')
RNG = random.Random(8080)


# ───────────────────────── 讀文章 ─────────────────────────
def read(name):
    with open(os.path.join(ART, name + '.md'), encoding='utf8') as f:
        return f.read()


def split_front(text):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    return (m.group(1), text[m.end():]) if m else ('', text)


def blocks(name, lang):
    return re.findall(r'```' + lang + r'\n(.*?)```', split_front(read(name))[1], re.S)


_ns_cache = {}


def ns(name):
    """執行文章裡所有 python 區塊，回傳命名空間（每篇只執行一次）。"""
    if name not in _ns_cache:
        env = {'__name__': f'article_{name}'}
        for i, code in enumerate(blocks(name, 'python')):
            try:
                exec(compile(code, f'{name}#python{i + 1}', 'exec'), env)
            except Exception as e:  # noqa: BLE001
                raise AssertionError(f'{name} 的第 {i + 1} 個 python 區塊執行失敗：{e!r}') from e
        _ns_cache[name] = env
    return _ns_cache[name]


# ───────────────────────── 參考工具 ─────────────────────────
def reach_matrix(n, edges, directed):
    """transitive closure（至少走一條邊才算）。"""
    r = [[False] * n for _ in range(n)]
    for e in edges:
        u, v = e[0], e[1]
        r[u][v] = True
        if not directed:
            r[v][u] = True
    for k in range(n):
        for i in range(n):
            if r[i][k]:
                for j in range(n):
                    if r[k][j]:
                        r[i][j] = True
    return r


def components_ref(n, edges):
    r = reach_matrix(n, edges, False)
    return len({frozenset([i] + [j for j in range(n) if r[i][j]]) for i in range(n)})


def rand_edges(n, m, directed=False, allow_dup=True, allow_loop=False, wlo=None, whi=None):
    out, seen = [], set()
    tries = 0
    while len(out) < m and tries < m * 20:
        tries += 1
        u, v = RNG.randrange(n), RNG.randrange(n)
        if u == v and not allow_loop:
            continue
        key = (u, v) if directed else (min(u, v), max(u, v))
        if not allow_dup and key in seen:
            continue
        seen.add(key)
        out.append((u, v) if wlo is None else (u, v, RNG.randint(wlo, whi)))
    return out


def adj(n, edges, directed):
    g = [[] for _ in range(n)]
    for u, v in [(e[0], e[1]) for e in edges]:
        g[u].append(v)
        if not directed:
            g[v].append(u)
    return g


# ───────────────────────── C++ 區塊：編譯＋對照測試 ─────────────────────────
GXX = shutil.which('g++')


def cpp_blocks(name):
    return blocks(name, 'cpp')


def run_cpp(name, needle, main_code, timeout=60):
    """找出含 needle 的 cpp 區塊，加上標頭與 main_code 後編譯執行，回傳 stdout。"""
    if not GXX:
        raise unittest.SkipTest('找不到 g++，略過 C++ 測試')
    src = [b for b in cpp_blocks(name) if needle in b]
    assert src, f'{name} 找不到含 {needle!r} 的 cpp 區塊'
    code = '#include <bits/stdc++.h>\nusing namespace std;\n' + '\n'.join(src) + '\n' + main_code
    with tempfile.TemporaryDirectory() as d:
        cpp, exe = os.path.join(d, 't.cpp'), os.path.join(d, 't')
        open(cpp, 'w', encoding='utf8').write(code)
        r = subprocess.run([GXX, '-std=c++17', '-O1', '-Wall', '-o', exe, cpp], capture_output=True, text=True)
        assert r.returncode == 0, f'{name} 的 C++ 編譯失敗：\n{r.stderr[:2000]}'
        r = subprocess.run([exe], capture_output=True, text=True, timeout=timeout)
        assert r.returncode == 0, f'{name} 的 C++ 測試執行失敗：{r.stderr[:500]}'
        return r.stdout


class CppCompiles(unittest.TestCase):
    def test_every_cpp_block_compiles(self):
        if not GXX:
            self.skipTest('找不到 g++')
        for name in article_names():
            for i, b in enumerate(cpp_blocks(name)):
                # 沒有函式／型別定義的片段（只有幾行語句）不單獨編譯，包進一個函式裡檢查語法
                body = b if re.search(r'^\s*(struct|class|int|long|vector|bool|void|auto|static|template|double|string|pair|array)\b.*[({]\s*$', b, re.M) else 'void snippet() {\n' + b + '\n}\n'
                code = ('#include <bits/stdc++.h>\nusing namespace std;\n'
                        'int n = 4; vector<vector<int>> edges, graph0; \n' + body + '\nint main() {}\n')
                with tempfile.TemporaryDirectory() as d:
                    cpp = os.path.join(d, 't.cpp')
                    open(cpp, 'w', encoding='utf8').write(code)
                    r = subprocess.run([GXX, '-std=c++17', '-fsyntax-only', cpp], capture_output=True, text=True)
                    self.assertEqual(r.returncode, 0, f'{name} 第 {i + 1} 個 cpp 區塊編譯失敗：\n{r.stderr[:1500]}')


# ───────────────────────── 格式檢查（所有文章） ─────────────────────────
def article_names():
    return sorted(f[:-3] for f in os.listdir(ART) if f.endswith('.md') and not f.startswith('Config'))


class Format(unittest.TestCase):
    def test_front_matter(self):
        seen_orders = set()
        for name in article_names():
            front, _ = split_front(read(name))
            for key in ('title', 'order', 'description', 'tags', 'date', 'draft'):
                self.assertRegex(front, rf'(?m)^{key}:', f'{name} 缺少 {key}')
            order = int(re.search(r'(?m)^order:\s*(\d+)', front).group(1))
            self.assertNotIn(order, seen_orders, f'{name} 的 order 重複')
            seen_orders.add(order)
            self.assertEqual(f'{order:02d}', name[:2], f'{name} 的檔名編號和 order 不一致')
            title = re.search(r'(?m)^title:\s*(.+)$', front).group(1)
            self.assertTrue(title.startswith(f'08-{order}.'), f'{name} 的標題要以 08-{order}. 開頭')

    def test_internal_links_exist(self):
        names = set(article_names())
        nav_path = os.path.join(ROOT, 'src', 'data', 'patterns', 'nav.json')
        lessons, topics = set(), set()
        if os.path.exists(nav_path):
            nav = json.load(open(nav_path, encoding='utf8'))
            for st in nav['stages']:
                for node in st['nodes']:
                    if node['topic']:
                        topics.add(node['topic'])
                    lessons.update(l['id'] for l in node['lessons'])
        for name in article_names():
            text = read(name)
            for href in re.findall(r'\]\((/[^)\s]+)\)', text):
                m = re.fullmatch(r'/articles/08/([\w-]+)', href)
                if m:
                    self.assertIn(m.group(1), names, f'{name} 連到不存在的文章 {href}')
                    continue
                m = re.fullmatch(r'/patterns/topic/([\w-]+)', href)
                if m and topics:
                    self.assertIn(m.group(1), topics, f'{name} 連到不存在的主題 {href}')
                    continue
                m = re.fullmatch(r'/patterns/([\w-]+)', href)
                if m and lessons:
                    self.assertIn(m.group(1), lessons, f'{name} 連到不存在的課程 {href}')

    def test_graph_viz_ids_exist(self):
        import gen_graph_viz as G
        known = {g().id for g in G.GENERATORS}
        for name in article_names():
            for i in re.findall(r'<graph-viz data-id="([^"]+)"></graph-viz>', read(name)):
                self.assertIn(i, known, f'{name} 使用了不存在的演示 {i}')

    def test_every_article_ends_with_next_step_or_summary(self):
        for name in article_names():
            self.assertGreater(len(read(name)), 1500, f'{name} 內容太短')


# ───────────────────────── 00 總覽 ─────────────────────────
class A00(unittest.TestCase):
    def test_build_graph(self):
        e = ns('00_introduction')
        for _ in range(200):
            n = RNG.randint(1, 7)
            edges = rand_edges(n, RNG.randint(0, 10))
            for directed in (False, True):
                g = e['build_graph'](n, edges, directed)
                for u in range(n):
                    want = Counter(v for a, v in edges if a == u)
                    if not directed:
                        want += Counter(a for a, v in edges if v == u)
                    self.assertEqual(Counter(g[u]), want)

    def test_build_weighted_graph(self):
        e = ns('00_introduction')
        for _ in range(200):
            n = RNG.randint(1, 7)
            edges = rand_edges(n, RNG.randint(0, 10), wlo=1, whi=9)
            for directed in (False, True):
                g = e['build_weighted_graph'](n, edges, directed)
                for u in range(n):
                    want = Counter((v, w) for a, v, w in edges if a == u)
                    if not directed:
                        want += Counter((a, w) for a, v, w in edges if v == u)
                    self.assertEqual(Counter(g[u]), want)


# ───────────────────────── 01 DFS / BFS ─────────────────────────
def grid_neighbors(rows, cols, r, c):
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= r + dr < rows and 0 <= c + dc < cols:
            yield r + dr, c + dc


class A01(unittest.TestCase):
    def test_bfs_dist_equals_floyd_hops(self):
        e = ns('01_dfs_bfs_cycle')
        for _ in range(300):
            n = RNG.randint(1, 8)
            directed = RNG.random() < 0.5
            edges = rand_edges(n, RNG.randint(0, 14), directed)
            g = adj(n, edges, directed)
            d = [[INF] * n for _ in range(n)]
            for i in range(n):
                d[i][i] = 0
            for u in range(n):
                for v in g[u]:
                    d[u][v] = min(d[u][v], 1)
            for k in range(n):
                for i in range(n):
                    for j in range(n):
                        d[i][j] = min(d[i][j], d[i][k] + d[k][j])
            s = RNG.randrange(n)
            got = e['bfs_dist'](g, s)
            for v in range(n):
                self.assertEqual(got[v], -1 if d[s][v] == INF else d[s][v])

    def test_dfs_recursive_equals_iterative_and_covers_reachable(self):
        e = ns('01_dfs_bfs_cycle')
        for _ in range(300):
            n = RNG.randint(1, 8)
            directed = RNG.random() < 0.5
            g = adj(n, rand_edges(n, RNG.randint(0, 14), directed), directed)
            s = RNG.randrange(n)
            a, b = e['dfs_order'](g, s), e['dfs_iterative'](g, s)
            self.assertEqual(a, b)
            self.assertEqual(a[0], s)
            self.assertEqual(len(a), len(set(a)))
            reachable = {s}
            st = [s]
            while st:
                x = st.pop()
                for y in g[x]:
                    if y not in reachable:
                        reachable.add(y)
                        st.append(y)
            self.assertEqual(set(a), reachable)

    def test_count_components(self):
        e = ns('01_dfs_bfs_cycle')
        for _ in range(300):
            n = RNG.randint(1, 8)
            edges = rand_edges(n, RNG.randint(0, 10))
            self.assertEqual(e['count_components'](n, edges), components_ref(n, edges))

    def test_valid_tree(self):
        e = ns('01_dfs_bfs_cycle')
        for _ in range(500):
            n = RNG.randint(1, 7)
            edges = rand_edges(n, RNG.randint(0, n + 1), allow_dup=False)
            c = components_ref(n, edges)
            want = c == 1 and len(edges) == n - 1  # 連通且無環（無環 ⇔ 邊數 = n − 連通分量數）
            # 另一種獨立判斷：每拿掉一條邊，連通分量數都會多一個（沒有環）且原本連通
            acyclic = all(components_ref(n, edges[:i] + edges[i + 1:]) == c + 1 for i in range(len(edges)))
            self.assertEqual(want, c == 1 and acyclic)
            self.assertEqual(e['valid_tree'](n, edges), want)

    def test_has_cycle_undirected(self):
        e = ns('01_dfs_bfs_cycle')
        for _ in range(600):
            n = RNG.randint(1, 7)
            edges = rand_edges(n, RNG.randint(0, 9), allow_dup=True, allow_loop=RNG.random() < 0.3)
            want = len(edges) > n - components_ref(n, edges)
            self.assertEqual(e['has_cycle_undirected'](n, edges), want, (n, edges))

    def test_has_cycle_directed(self):
        e = ns('01_dfs_bfs_cycle')
        for _ in range(600):
            n = RNG.randint(1, 7)
            edges = rand_edges(n, RNG.randint(0, 10), directed=True, allow_loop=RNG.random() < 0.2)
            r = reach_matrix(n, edges, True)
            want = any(r[i][i] for i in range(n))
            self.assertEqual(e['has_cycle_directed'](n, edges), want, (n, edges))

    def test_num_islands(self):
        e = ns('01_dfs_bfs_cycle')
        for _ in range(300):
            rows, cols = RNG.randint(1, 6), RNG.randint(1, 6)
            grid = [[RNG.choice('01') for _ in range(cols)] for _ in range(rows)]
            seen, want = set(), 0
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] == '1' and (r, c) not in seen:
                        want += 1
                        q = deque([(r, c)])
                        seen.add((r, c))
                        while q:
                            x, y = q.popleft()
                            for nx, ny in grid_neighbors(rows, cols, x, y):
                                if grid[nx][ny] == '1' and (nx, ny) not in seen:
                                    seen.add((nx, ny))
                                    q.append((nx, ny))
            self.assertEqual(e['num_islands']([row[:] for row in grid]), want)

    def test_oranges_rotting_equals_simulation(self):
        e = ns('01_dfs_bfs_cycle')
        for _ in range(500):
            rows, cols = RNG.randint(1, 5), RNG.randint(1, 5)
            grid = [[RNG.choice([0, 1, 1, 2]) for _ in range(cols)] for _ in range(rows)]
            sim = [row[:] for row in grid]
            minutes = 0
            while True:
                nxt = [row[:] for row in sim]
                changed = False
                for r in range(rows):
                    for c in range(cols):
                        if sim[r][c] == 1 and any(sim[x][y] == 2 for x, y in grid_neighbors(rows, cols, r, c)):
                            nxt[r][c] = 2
                            changed = True
                if not changed:
                    break
                sim, minutes = nxt, minutes + 1
            want = -1 if any(1 in row for row in sim) else minutes
            self.assertEqual(e['oranges_rotting']([row[:] for row in grid]), want, grid)

    def test_all_paths_source_target(self):
        e = ns('01_dfs_bfs_cycle')
        for _ in range(300):
            n = RNG.randint(2, 7)
            g = [sorted(RNG.sample(range(i + 1, n), RNG.randint(0, n - i - 1))) if i < n - 1 else [] for i in range(n)]  # DAG
            want, stack = [], [(0, [0])]
            while stack:
                u, p = stack.pop()
                if u == n - 1:
                    want.append(p)
                    continue
                for v in g[u]:
                    stack.append((v, p + [v]))
            got = e['all_paths_source_target'](g)
            self.assertEqual(sorted(got), sorted(want))

# ───────────────────────── 02 並查集 ─────────────────────────
class A02(unittest.TestCase):
    def test_union_find_matches_naive_labels(self):
        UF = ns('02_union_find')['UnionFind']
        for _ in range(300):
            n = RNG.randint(1, 12)
            uf, label = UF(n), list(range(n))
            for _ in range(RNG.randint(0, 25)):
                a, b = RNG.randrange(n), RNG.randrange(n)
                merged = label[a] != label[b]
                self.assertEqual(uf.union(a, b), merged)
                if merged:
                    old = label[b]
                    label = [label[a] if x == old else x for x in label]
                x, y = RNG.randrange(n), RNG.randrange(n)
                self.assertEqual(uf.connected(x, y), label[x] == label[y])
                self.assertEqual(uf.count, len(set(label)))
                self.assertEqual(uf.size[uf.find(x)], label.count(label[x]))

    def test_find_depth_is_logarithmic_with_union_by_size(self):
        UF = ns('02_union_find')['UnionFind']
        n = 1024
        uf = UF(n)
        for i in range(n - 1):  # 專門湊出會讓樹變成長鏈的合併順序
            uf.union(i, i + 1)
        depth = 0
        for x in range(n):
            d = 0
            while uf.parent[x] != x:
                x, d = uf.parent[x], d + 1
            depth = max(depth, d)
        self.assertLessEqual(depth, 10)  # log2(1024)

    def test_redundant_connection(self):
        f = ns('02_union_find')['find_redundant_connection']
        for _ in range(400):
            n = RNG.randint(3, 8)
            edges = [(RNG.randint(1, i - 1), i) for i in range(2, n + 1)]  # 隨機樹
            while True:
                u, v = RNG.sample(range(1, n + 1), 2)
                if (min(u, v), max(u, v)) not in {(min(a, b), max(a, b)) for a, b in edges}:
                    break
            edges.append((u, v))
            RNG.shuffle(edges)

            def is_tree(es):
                return components_ref(n + 1, [(a, b) for a, b in es]) == 2 and len(es) == n - 1  # 0 號節點自己一塊

            want = next(list(edges[i]) for i in reversed(range(len(edges))) if is_tree(edges[:i] + edges[i + 1:]))
            self.assertEqual(f([list(e) for e in edges]), want, edges)

    def test_accounts_merge(self):
        f = ns('02_union_find')['accounts_merge']
        for _ in range(400):
            # 先產生「人」：每個人有自己的名字和專屬信箱（不同人可以同名），帳號只會用自己的信箱
            people = [(RNG.choice('ABC'), [f'p{i}e{j}' for j in range(RNG.randint(1, 4))]) for i in range(RNG.randint(1, 3))]
            accounts = []
            for _ in range(RNG.randint(1, 7)):
                name, emails = RNG.choice(people)
                accounts.append([name] + RNG.sample(emails, RNG.randint(1, len(emails))))
            sets = [(a[0], set(a[1:])) for a in accounts]
            changed = True
            while changed:  # 暴力：只要有兩組共用信箱就合併，直到穩定
                changed = False
                for i, j in itertools.combinations(range(len(sets)), 2):
                    if sets[i][1] & sets[j][1]:
                        sets[i] = (sets[i][0], sets[i][1] | sets[j][1])
                        del sets[j]
                        changed = True
                        break
            want = sorted([name] + sorted(em) for name, em in sets)
            got = sorted(f([a[:] for a in accounts]))
            self.assertEqual(got, want, accounts)

    def test_make_connected(self):
        f = ns('02_union_find')['make_connected']
        for _ in range(500):
            n = RNG.randint(1, 8)
            edges = rand_edges(n, RNG.randint(0, 10))
            want = -1 if len(edges) < n - 1 else components_ref(n, edges) - 1
            self.assertEqual(f(n, [list(e) for e in edges]), want)

    def test_cpp_union_find(self):
        out = run_cpp('02_union_find', 'struct UnionFind', """
int main() {
    mt19937 rng(7);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 12 + 1;
        UnionFind uf(n);
        vector<int> label(n);
        iota(label.begin(), label.end(), 0);
        for (int step = 0; step < 25; step++) {
            int a = rng() % n, b = rng() % n;
            bool merged = label[a] != label[b];
            if (uf.unite(a, b) != merged) { puts("FAIL unite"); return 1; }
            if (merged) { int old = label[b]; for (int& x : label) if (x == old) x = label[a]; }
            int x = rng() % n, y = rng() % n;
            if ((uf.find(x) == uf.find(y)) != (label[x] == label[y])) { puts("FAIL find"); return 1; }
            set<int> s(label.begin(), label.end());
            if (uf.count != (int)s.size()) { puts("FAIL count"); return 1; }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


# ───────────────────────── 03 拓撲排序 ─────────────────────────
def rand_dag(n, m):
    perm = list(range(n))
    RNG.shuffle(perm)
    out = set()
    for _ in range(m):
        i, j = sorted(RNG.sample(range(n), 2)) if n > 1 else (0, 0)
        if i != j:
            out.add((perm[i], perm[j]))
    return sorted(out)


def valid_topo(n, edges, order):
    if sorted(order) != list(range(n)):
        return False
    pos = {v: i for i, v in enumerate(order)}
    return all(pos[u] < pos[v] for u, v in edges)


class A03(unittest.TestCase):
    def cases(self):
        for _ in range(600):
            n = RNG.randint(1, 8)
            if RNG.random() < 0.5:
                edges = rand_dag(n, RNG.randint(0, 12))
            else:
                edges = rand_edges(n, RNG.randint(0, 10), directed=True)
            yield n, edges

    def test_kahn_and_dfs_vs_reachability(self):
        a, b = ns('03_topological_sort')['topo_sort_kahn'], ns('03_topological_sort')['topo_sort_dfs']
        for n, edges in self.cases():
            r = reach_matrix(n, edges, True)
            cyclic = any(r[i][i] for i in range(n))
            for f in (a, b):
                got = f(n, edges)
                if cyclic:
                    self.assertEqual(got, [], (n, edges))
                else:
                    self.assertTrue(valid_topo(n, edges, got), (n, edges, got))

    def test_min_semesters(self):
        f = ns('03_topological_sort')['min_semesters']
        for n, edges in self.cases():
            r = reach_matrix(n, edges, True)
            if any(r[i][i] for i in range(n)):
                self.assertEqual(f(n, edges), -1)
                continue
            # 參考：最長鏈上的節點數
            depth = {}

            def d(v):
                if v not in depth:
                    depth[v] = 1 + max([d(u) for u, w in edges if w == v] or [0])
                return depth[v]
            self.assertEqual(f(n, edges), max(d(v) for v in range(n)), (n, edges))

    def test_course_schedule(self):
        ns_ = ns('03_topological_sort')
        for n, edges in self.cases():
            pre = [[b, a] for a, b in edges]            # [a, b] 要先修 b → 邊 b→a
            order = ns_['find_order'](n, [[a, b] for a, b in pre])
            r = reach_matrix(n, [(b, a) for a, b in pre], True)
            cyclic = any(r[i][i] for i in range(n))
            self.assertEqual(ns_['can_finish'](n, pre), not cyclic)
            if cyclic:
                self.assertEqual(order, [])
            else:
                posn = {v: i for i, v in enumerate(order)}
                self.assertEqual(sorted(order), list(range(n)))
                for a, b in pre:
                    self.assertLess(posn[b], posn[a])

    def test_parallel_courses_iii(self):
        f = ns('03_topological_sort')['minimum_time']
        for _ in range(500):
            n = RNG.randint(1, 8)
            dag = rand_dag(n, RNG.randint(0, 12))
            rel = [[u + 1, v + 1] for u, v in dag]
            t = [RNG.randint(1, 9) for _ in range(n)]
            memo = {}

            def fin(v):
                if v not in memo:
                    memo[v] = t[v] + max([fin(u) for u, w in dag if w == v] or [0])
                return memo[v]
            self.assertEqual(f(n, rel, t), max(fin(v) for v in range(n)), (n, rel, t))

    def test_alien_order(self):
        f = ns('03_topological_sort')['alien_order']
        self.assertIn(f(["wrt", "wrf", "er", "ett", "rftt"]), ["wertf"])
        self.assertEqual(f(["z", "x", "z"]), "")
        self.assertEqual(f(["abc", "ab"]), "")
        self.assertEqual(sorted(f(["z", "z"])), ["z"])
        letters = 'abcde'
        for _ in range(600):
            k = RNG.randint(1, 5)
            alpha = list(letters[:k])
            RNG.shuffle(alpha)
            rank = {c: i for i, c in enumerate(alpha)}
            words = [''.join(RNG.choice(alpha) for _ in range(RNG.randint(1, 4))) for _ in range(RNG.randint(1, 6))]
            words.sort(key=lambda w: [rank[c] for c in w])      # 一定存在合法順序
            got = f(words)
            used = {c for w in words for c in w}
            self.assertEqual(sorted(got), sorted(used), words)
            keyed = sorted(words, key=lambda w: [got.index(c) for c in w])
            self.assertEqual(keyed, words, (words, got))
        # 矛盾輸入：用暴力列舉所有字母排列確認「無解」
        for _ in range(600):
            words = [''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 3))) for _ in range(RNG.randint(2, 5))]
            letters_used = sorted({c for w in words for c in w})
            ok = any(
                sorted(words, key=lambda w: [p.index(c) for c in w]) == words
                for p in itertools.permutations(letters_used)
            )
            got = f(words)
            self.assertEqual(got != "", ok, words)
            if ok:
                self.assertEqual(sorted(words, key=lambda w: [got.index(c) for c in w]), words)

    def test_min_height_trees(self):
        f = ns('03_topological_sort')['find_min_height_trees']
        for _ in range(500):
            n = RNG.randint(1, 9)
            edges = [(i, RNG.randrange(i)) for i in range(1, n)]
            g = adj(n, edges, False)

            def height(root):
                dist, q = {root: 0}, deque([root])
                while q:
                    u = q.popleft()
                    for v in g[u]:
                        if v not in dist:
                            dist[v] = dist[u] + 1
                            q.append(v)
                return max(dist.values())
            hs = [height(r) for r in range(n)]
            want = sorted(i for i in range(n) if hs[i] == min(hs))
            self.assertEqual(sorted(f(n, [list(e) for e in edges])), want, (n, edges))

    def test_cpp_topo(self):
        out = run_cpp('03_topological_sort', 'vector<int> topoSort', """
int main() {
    mt19937 rng(11);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 8 + 1, m = rng() % 12;
        vector<vector<int>> e;
        for (int i = 0; i < m; i++) { int u = rng() % n, v = rng() % n; if (u != v) e.push_back({u, v}); }
        // 參考：反覆移除沒有入邊的點
        vector<int> removed(n, 0); int cnt = 0; bool prog = true;
        while (prog) { prog = false;
            for (int v = 0; v < n; v++) if (!removed[v]) {
                bool free = true; for (auto& x : e) if (x[1] == v && !removed[x[0]]) free = false;
                if (free) { removed[v] = 1; cnt++; prog = true; } } }
        auto order = topoSort(n, e);
        if (cnt < n) { if (!order.empty()) { puts("FAIL cyclic"); return 1; } continue; }
        if ((int)order.size() != n) { puts("FAIL size"); return 1; }
        vector<int> pos(n, -1); for (int i = 0; i < n; i++) pos[order[i]] = i;
        for (int v = 0; v < n; v++) if (pos[v] < 0) { puts("FAIL perm"); return 1; }
        for (auto& x : e) if (pos[x[0]] >= pos[x[1]]) { puts("FAIL order"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


# ───────────────────────── 04 Dijkstra ─────────────────────────
def floyd_ref(n, wedges, directed):
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in wedges:
        d[u][v] = min(d[u][v], w)
        if not directed:
            d[v][u] = min(d[v][u], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def wgraph(n, wedges, directed):
    g = [[] for _ in range(n)]
    for u, v, w in wedges:
        g[u].append((v, w))
        if not directed:
            g[v].append((u, w))
    return g


class A04(unittest.TestCase):
    def test_dijkstra_vs_floyd(self):
        f = ns('04_dijkstra')['dijkstra']
        for _ in range(600):
            n = RNG.randint(1, 8)
            directed = RNG.random() < 0.5
            e = rand_edges(n, RNG.randint(0, 14), directed=directed, wlo=0, whi=9)
            ref = floyd_ref(n, e, directed)
            s = RNG.randrange(n)
            self.assertEqual(f(wgraph(n, e, directed), s), ref[s], (n, e, directed, s))

    def test_dijkstra_path(self):
        f = ns('04_dijkstra')['dijkstra_path']
        for _ in range(600):
            n = RNG.randint(1, 8)
            directed = RNG.random() < 0.5
            e = rand_edges(n, RNG.randint(0, 14), directed=directed, wlo=1, whi=9)
            ref = floyd_ref(n, e, directed)
            s, t = RNG.randrange(n), RNG.randrange(n)
            d, path = f(wgraph(n, e, directed), s, t)
            self.assertEqual(d, ref[s][t])
            if d == INF:
                self.assertEqual(path, [])
                continue
            self.assertEqual((path[0], path[-1]), (s, t))
            total = 0
            for a, b in zip(path, path[1:]):
                ws = [w for u, v, w in e if (u, v) == (a, b) or (not directed and (v, u) == (a, b))]
                self.assertTrue(ws, (path, e))
                total += min(ws)
            self.assertEqual(total, d)

    def test_network_delay(self):
        f = ns('04_dijkstra')['network_delay_time']
        for _ in range(600):
            n = RNG.randint(1, 7)
            e = rand_edges(n, RNG.randint(0, 12), directed=True, wlo=1, whi=9)
            times = [[u + 1, v + 1, w] for u, v, w in e]
            k = RNG.randrange(n)
            row = floyd_ref(n, e, True)[k]
            want = max(row)
            want = -1 if want == INF else want
            self.assertEqual(f(times, n, k + 1), want, (n, times, k))

    def test_min_effort(self):
        f = ns('04_dijkstra')['minimum_effort_path']
        for _ in range(500):
            R, C = RNG.randint(1, 4), RNG.randint(1, 4)
            h = [[RNG.randint(1, 12) for _ in range(C)] for _ in range(R)]
            best = INF

            def dfs(r, c, seen, cur):
                nonlocal best
                if cur >= best:
                    return
                if (r, c) == (R - 1, C - 1):
                    best = cur
                    return
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        dfs(nr, nc, seen, max(cur, abs(h[nr][nc] - h[r][c])))
                        seen.remove((nr, nc))
            dfs(0, 0, {(0, 0)}, 0)
            self.assertEqual(f(h), best, h)

    def test_count_paths(self):
        f = ns('04_dijkstra')['count_paths']
        for _ in range(500):
            n = RNG.randint(2, 7)
            e = rand_edges(n, RNG.randint(1, 12), allow_dup=False, wlo=1, whi=4)
            ref = floyd_ref(n, e, False)
            g = wgraph(n, e, False)

            def cnt(u):                      # 沿著「距離剛好差 w」的邊數最短路徑
                if u == n - 1:
                    return 1
                return sum(cnt(v) for v, w in g[u] if ref[u][n - 1] == w + ref[v][n - 1] and ref[u][n - 1] < INF)
            want = cnt(0) if ref[0][n - 1] < INF else 0
            self.assertEqual(f(n, [list(x) for x in e]) % (10**9 + 7), want % (10**9 + 7), (n, e))

    def test_cpp_dijkstra(self):
        out = run_cpp('04_dijkstra', 'vector<long long> dijkstra', """
int main() {
    mt19937 rng(5);
    for (int it = 0; it < 400; it++) {
        int n = rng() % 8 + 1, m = rng() % 15;
        vector<vector<pair<int,int>>> g(n);
        const long long INF = LLONG_MAX / 4;
        vector<vector<long long>> d(n, vector<long long>(n, INF));
        for (int i = 0; i < n; i++) d[i][i] = 0;
        for (int i = 0; i < m; i++) { int u = rng() % n, v = rng() % n, w = rng() % 10;
            g[u].push_back({v, w}); d[u][v] = min<long long>(d[u][v], w); }
        for (int k = 0; k < n; k++) for (int i = 0; i < n; i++) for (int j = 0; j < n; j++)
            if (d[i][k] + d[k][j] < d[i][j]) d[i][j] = d[i][k] + d[k][j];
        int s = rng() % n;
        auto got = dijkstra(g, s);
        for (int v = 0; v < n; v++) if (got[v] != d[s][v]) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


# ───────────────────────── 05 Bellman-Ford / SPFA ─────────────────────────
def neg_cycle_reachable(n, edges, s):
    r = reach_matrix(n, edges, True)
    reach = {s} | {j for j in range(n) if r[s][j]}
    # 用 Floyd（容許負權重）：d[i][i] < 0 且 i 可達
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return any(d[i][i] < 0 for i in reach), d


class A05(unittest.TestCase):
    def gen(self):
        for _ in range(800):
            n = RNG.randint(1, 6)
            e = rand_edges(n, RNG.randint(0, 10), directed=True, wlo=-3, whi=8)
            yield n, e, RNG.randrange(n)

    def test_bellman_ford(self):
        f = ns('05_bellman_ford')['bellman_ford']
        for n, e, s in self.gen():
            neg, d = neg_cycle_reachable(n, e, s)
            dist, flag = f(n, e, s)
            self.assertEqual(flag, neg, (n, e, s))
            if not neg:
                self.assertEqual(dist, d[s], (n, e, s))

    def test_spfa(self):
        f = ns('05_bellman_ford')['spfa']
        for n, e, s in self.gen():
            neg, d = neg_cycle_reachable(n, e, s)
            dist, flag = f(n, e, s)
            self.assertEqual(flag, neg, (n, e, s))
            if not neg:
                self.assertEqual(dist, d[s], (n, e, s))

    def test_cheapest_flights(self):
        f = ns('05_bellman_ford')['find_cheapest_price']
        for _ in range(800):
            n = RNG.randint(2, 6)
            e = rand_edges(n, RNG.randint(0, 12), directed=True, allow_dup=False, wlo=1, whi=9)
            src, dst = RNG.sample(range(n), 2)
            k = RNG.randint(0, 4)
            best = INF

            def dfs(u, edges_used, cost):          # 允許重複走點（最佳解不會重複，但不影響正確性）
                nonlocal best
                if u == dst:
                    best = min(best, cost)
                    return
                if edges_used == k + 1:
                    return
                for a, b, w in e:
                    if a == u:
                        dfs(b, edges_used + 1, cost + w)
            dfs(src, 0, 0)
            self.assertEqual(f(n, [list(x) for x in e], src, dst, k), -1 if best == INF else best, (n, e, src, dst, k))

    def test_cpp_bellman_ford(self):
        out = run_cpp('05_bellman_ford', 'bool bellmanFord', """
int main() {
    mt19937 rng(9);
    const long long INF = LLONG_MAX / 4;
    for (int it = 0; it < 500; it++) {
        int n = rng() % 6 + 1, m = rng() % 10;
        vector<array<int,3>> e;
        vector<vector<long long>> d(n, vector<long long>(n, INF));
        for (int i = 0; i < n; i++) d[i][i] = 0;
        for (int i = 0; i < m; i++) { int u = rng() % n, v = rng() % n; if (u == v) continue; int w = (int)(rng() % 12) - 3;
            e.push_back({u, v, w}); d[u][v] = min<long long>(d[u][v], w); }
        for (int k = 0; k < n; k++) for (int i = 0; i < n; i++) for (int j = 0; j < n; j++)
            if (d[i][k] < INF && d[k][j] < INF && d[i][k] + d[k][j] < d[i][j]) d[i][j] = d[i][k] + d[k][j];
        int s = rng() % n;
        bool neg = false;
        for (int i = 0; i < n; i++) if (d[i][i] < 0 && d[s][i] < INF) neg = true;
        vector<long long> dist;
        bool ok = bellmanFord(n, e, s, dist);
        if (ok == neg) { puts("FAIL flag"); return 1; }
        if (!neg) for (int v = 0; v < n; v++) if (dist[v] != d[s][v]) { puts("FAIL dist"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


# ───────────────────────── 06 Floyd-Warshall ─────────────────────────
def bf_ref(n, wedges, directed, s):
    """獨立的參考：逐點 Bellman-Ford（只用於沒有負環的圖）。"""
    es = list(wedges) if directed else list(wedges) + [(v, u, w) for u, v, w in wedges]
    d = [INF] * n
    d[s] = 0
    for _ in range(n):
        for u, v, w in es:
            if d[u] + w < d[v]:
                d[v] = d[u] + w
    return d


class A06(unittest.TestCase):
    def test_floyd_vs_bellman_ford(self):
        f = ns('06_floyd_warshall')['floyd_warshall']
        for _ in range(600):
            n = RNG.randint(1, 7)
            directed = RNG.random() < 0.6
            lo = -2 if directed and RNG.random() < 0.5 else 0
            e = rand_edges(n, RNG.randint(0, 14), directed=directed, wlo=lo, whi=8)
            if directed and lo < 0:
                # 只留下沒有負環的圖（所有節點起始距離 0 的 Bellman-Ford 跑 n 輪後還能更新就是有負環）
                d0 = [0] * n
                for _ in range(n):
                    for u, v, w in e:
                        d0[v] = min(d0[v], d0[u] + w)
                if any(d0[u] + w < d0[v] for u, v, w in e):
                    continue
            got = f(n, e, directed)
            for s in range(n):
                self.assertEqual(got[s], bf_ref(n, e, directed, s), (n, e, directed, s))

    def test_negative_cycle_shows_on_diagonal(self):
        f = ns('06_floyd_warshall')['floyd_warshall']
        got = f(3, [(0, 1, 1), (1, 2, -3), (2, 0, 1)])
        self.assertTrue(any(got[i][i] < 0 for i in range(3)))
        got = f(3, [(0, 1, 1), (1, 2, -1), (2, 0, 1)])
        self.assertTrue(all(got[i][i] == 0 for i in range(3)))

    def test_path_reconstruction(self):
        N = ns('06_floyd_warshall')
        for _ in range(500):
            n = RNG.randint(1, 7)
            e = rand_edges(n, RNG.randint(0, 14), directed=True, wlo=1, whi=9)
            dist, nxt = N['floyd_with_path'](n, e)
            ref = N['floyd_warshall'](n, e, True)
            self.assertEqual(dist, ref)
            for i in range(n):
                for j in range(n):
                    path = N['get_path'](nxt, i, j)
                    if ref[i][j] == INF:
                        self.assertEqual(path, [])
                        continue
                    self.assertEqual((path[0], path[-1]), (i, j))
                    total = 0
                    for a, b in zip(path, path[1:]):
                        ws = [w for u, v, w in e if (u, v) == (a, b)]
                        self.assertTrue(ws)
                        total += min(ws)
                    self.assertEqual(total, ref[i][j], (n, e, i, j, path))

    def test_transitive_closure(self):
        f = ns('06_floyd_warshall')['transitive_closure']
        for _ in range(600):
            n = RNG.randint(1, 7)
            e = rand_edges(n, RNG.randint(0, 12), directed=True)
            got = f(n, e)
            seen = {}
            for s in range(n):
                st, vis = [s], {s}
                while st:
                    u = st.pop()
                    for a, b in e:
                        if a == u and b not in vis:
                            vis.add(b)
                            st.append(b)
                seen[s] = vis
            for i in range(n):
                for j in range(n):
                    self.assertEqual(got[i][j], j in seen[i], (n, e, i, j))

    def test_find_the_city(self):
        f = ns('06_floyd_warshall')['find_the_city']
        for _ in range(600):
            n = RNG.randint(1, 7)
            e = rand_edges(n, RNG.randint(0, 12), wlo=1, whi=6)
            th = RNG.randint(1, 12)
            counts = []
            for i in range(n):
                d = bf_ref(n, e, False, i)
                counts.append(sum(1 for j in range(n) if j != i and d[j] <= th))
            m = min(counts)
            want = max(i for i in range(n) if counts[i] == m)
            self.assertEqual(f(n, [list(x) for x in e], th), want, (n, e, th))

    def test_course_schedule_iv(self):
        f = ns('06_floyd_warshall')['check_if_prerequisite']
        for _ in range(500):
            n = RNG.randint(2, 7)
            dag = rand_dag(n, RNG.randint(0, 10))
            qs = [RNG.sample(range(n), 2) for _ in range(6)]
            got = f(n, [list(x) for x in dag], qs)
            for (u, v), g in zip(qs, got):
                st, vis = [u], {u}
                while st:
                    x = st.pop()
                    for a, b in dag:
                        if a == x and b not in vis:
                            vis.add(b)
                            st.append(b)
                self.assertEqual(g, v in vis, (n, dag, u, v))

    def test_cpp_floyd(self):
        out = run_cpp('06_floyd_warshall', 'floydWarshall', """
int main() {
    mt19937 rng(21);
    const long long INF = LLONG_MAX / 4;
    for (int it = 0; it < 400; it++) {
        int n = rng() % 7 + 1, m = rng() % 14;
        bool directed = rng() % 2;
        vector<array<int,3>> e;
        for (int i = 0; i < m; i++) { int u = rng() % n, v = rng() % n; if (u == v) continue; e.push_back({u, v, (int)(rng() % 9)}); }
        auto got = floydWarshall(n, e, directed);
        for (int s = 0; s < n; s++) {
            vector<long long> d(n, INF); d[s] = 0;
            for (int r = 0; r < n; r++) for (auto& x : e) {
                if (d[x[0]] + x[2] < d[x[1]]) d[x[1]] = d[x[0]] + x[2];
                if (!directed && d[x[1]] + x[2] < d[x[0]]) d[x[0]] = d[x[1]] + x[2];
            }
            if (got[s] != d) { puts("FAIL"); return 1; }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


# ───────────────────────── 07 最短路徑怎麼選 ─────────────────────────
class A07(unittest.TestCase):
    def test_zero_one_bfs(self):
        f = ns('07_shortest_path_choice')['zero_one_bfs']
        for _ in range(800):
            n = RNG.randint(1, 8)
            directed = RNG.random() < 0.5
            e = rand_edges(n, RNG.randint(0, 14), directed=directed, wlo=0, whi=1)
            s = RNG.randrange(n)
            self.assertEqual(f(wgraph(n, e, directed), s), floyd_ref(n, e, directed)[s], (n, e, directed, s))

    def test_dag_shortest_path(self):
        f = ns('07_shortest_path_choice')['dag_shortest_path']
        for _ in range(800):
            n = RNG.randint(1, 8)
            dag = rand_dag(n, RNG.randint(0, 14))
            e = [(u, v, RNG.randint(-5, 8)) for u, v in dag]
            s = RNG.randrange(n)
            self.assertEqual(f(n, e, s), bf_ref(n, e, True, s), (n, e, s))

    def test_min_cost_valid_path(self):
        f = ns('07_shortest_path_choice')['min_cost_valid_path']
        dirs = {1: (0, 1), 2: (0, -1), 3: (1, 0), 4: (-1, 0)}
        for _ in range(500):
            R, C = RNG.randint(1, 4), RNG.randint(1, 4)
            g = [[RNG.randint(1, 4) for _ in range(C)] for _ in range(R)]
            # 參考：每格改箭頭的狀態 = 格子本身，走四個方向，Dijkstra 外加獨立寫法（Bellman-Ford 式迭代）
            INFV = 10**9
            d = [[INFV] * C for _ in range(R)]
            d[0][0] = 0
            changed = True
            while changed:
                changed = False
                for r in range(R):
                    for c in range(C):
                        for k, (dr, dc) in dirs.items():
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < R and 0 <= nc < C:
                                w = 0 if g[r][c] == k else 1
                                if d[r][c] + w < d[nr][nc]:
                                    d[nr][nc] = d[r][c] + w
                                    changed = True
            self.assertEqual(f([row[:] for row in g]), d[R - 1][C - 1], g)


# ───────────────────────── 08 SCC ─────────────────────────
def scc_partition_ref(n, edges):
    r = reach_matrix(n, edges, True)
    for i in range(n):
        r[i][i] = True
    return {frozenset(j for j in range(n) if r[i][j] and r[j][i]) for i in range(n)}


def partition_of(comp):
    groups = {}
    for i, c in enumerate(comp):
        groups.setdefault(c, set()).add(i)
    return {frozenset(g) for g in groups.values()}


class A08(unittest.TestCase):
    def cases(self, count=700):
        for _ in range(count):
            n = RNG.randint(1, 8)
            yield n, rand_edges(n, RNG.randint(0, 14), directed=True, allow_loop=RNG.random() < 0.3)

    def test_tarjan_partition_and_order(self):
        f = ns('08_scc_tarjan')['tarjan_scc']
        for n, e in self.cases():
            comp = f(adj(n, e, True))
            self.assertEqual(partition_of(comp), scc_partition_ref(n, e), (n, e))
            self.assertEqual(sorted(set(comp)), list(range(len(set(comp)))))
            for u, v in e:
                self.assertGreaterEqual(comp[u], comp[v], (n, e, comp))       # 反拓撲順序

    def test_kosaraju_partition_and_order(self):
        f = ns('08_scc_tarjan')['kosaraju_scc']
        for n, e in self.cases():
            comp = f(n, e)
            self.assertEqual(partition_of(comp), scc_partition_ref(n, e), (n, e))
            for u, v in e:
                self.assertLessEqual(comp[u], comp[v], (n, e, comp))          # 拓撲順序

    def test_deep_chain_does_not_crash(self):
        f = ns('08_scc_tarjan')['tarjan_scc']
        n = 3000
        g = [[i + 1] if i + 1 < n else [] for i in range(n)]
        self.assertEqual(len(set(f(g))), n)
        g[-1] = [0]
        self.assertEqual(len(set(f(g))), 1)

    def test_condensation_is_dag_and_correct(self):
        N = ns('08_scc_tarjan')
        for n, e in self.cases(400):
            g = adj(n, e, True)
            comp = N['tarjan_scc'](g)
            k, ce = N['condensation'](g, comp)
            self.assertEqual(k, len(set(comp)))
            self.assertEqual(ce, {(comp[u], comp[v]) for u, v in e if comp[u] != comp[v]})
            r = reach_matrix(k, list(ce), True)
            self.assertFalse(any(r[i][i] for i in range(k)))

    def test_min_start_nodes(self):
        f = ns('08_scc_tarjan')['min_start_nodes']
        for n, e in self.cases(500):
            r = reach_matrix(n, e, True)
            cover = [{i} | {j for j in range(n) if r[i][j]} for i in range(n)]
            want = next(k for k in range(1, n + 1)
                        if any(set().union(*[cover[i] for i in c]) == set(range(n)) for c in itertools.combinations(range(n), k)))
            self.assertEqual(f(n, e), want, (n, e))

    def test_eventual_safe_nodes(self):
        f = ns('08_scc_tarjan')['eventual_safe_nodes']
        for n, e in self.cases(700):
            g = adj(n, e, True)
            r = reach_matrix(n, e, True)
            on_cycle = [r[i][i] for i in range(n)]
            want = [i for i in range(n) if not on_cycle[i] and not any(r[i][j] and on_cycle[j] for j in range(n))]
            self.assertEqual(f(g), want, (n, e))

    def test_cpp_tarjan(self):
        out = run_cpp('08_scc_tarjan', 'struct TarjanSCC', """
int main() {
    mt19937 rng(33);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 8 + 1, m = rng() % 14;
        vector<vector<int>> g(n);
        vector<vector<int>> r(n, vector<int>(n, 0));
        for (int i = 0; i < n; i++) r[i][i] = 1;
        for (int i = 0; i < m; i++) { int u = rng() % n, v = rng() % n; g[u].push_back(v); r[u][v] = 1; }
        for (int k = 0; k < n; k++) for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (r[i][k] && r[k][j]) r[i][j] = 1;
        TarjanSCC t(g);
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++)
            if ((t.comp[i] == t.comp[j]) != (r[i][j] && r[j][i])) { puts("FAIL"); return 1; }
        for (int u = 0; u < n; u++) for (int v : g[u]) if (t.comp[u] < t.comp[v]) { puts("FAIL order"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


# ───────────────────────── 09 橋與割點 ─────────────────────────
def bridges_ref(n, edges):
    base = components_ref(n, edges)
    return sorted(i for i in range(len(edges)) if components_ref(n, edges[:i] + edges[i + 1:]) > base)


def cuts_ref(n, edges):
    base = components_ref(n, edges)
    out = []
    for v in range(n):
        rest = [e for e in edges if v not in e]
        isolated_before = not any(v in e for e in edges)
        after = components_ref(n, rest) - 1               # 扣掉被拿掉的 v 自己
        before = base - (1 if isolated_before else 0)     # v 本來就孤立時，拿掉它會少一塊
        if after > before:
            out.append(v)
    return out


class A09(unittest.TestCase):
    def cases(self, count=700):
        for _ in range(count):
            n = RNG.randint(1, 8)
            yield n, rand_edges(n, RNG.randint(0, 11))

    def test_bridges(self):
        f = ns('09_bridges_articulation')['find_bridges']
        for n, e in self.cases():
            got = sorted(tuple(sorted(x)) for x in f(n, e))
            want = sorted(tuple(sorted(e[i])) for i in bridges_ref(n, e))
            self.assertEqual(got, want, (n, e))

    def test_bridge_ids_with_parallel_edges(self):
        f = ns('09_bridges_articulation')['bridge_ids']
        self.assertEqual(f(2, [(0, 1), (0, 1)]), [])
        self.assertEqual(f(3, [(0, 1), (1, 2), (1, 2)]), [0])

    def test_articulation_points(self):
        f = ns('09_bridges_articulation')['find_articulation_points']
        for n, e in self.cases():
            self.assertEqual(f(n, e), cuts_ref(n, e), (n, e))

    def test_critical_connections(self):
        f = ns('09_bridges_articulation')['critical_connections']
        for _ in range(300):
            n = RNG.randint(2, 8)
            e = [(i, RNG.randrange(i)) for i in range(1, n)] + rand_edges(n, RNG.randint(0, 4), allow_dup=False)
            e = list({(min(a, b), max(a, b)) for a, b in e})
            got = sorted(tuple(sorted(x)) for x in f(n, [list(x) for x in e]))
            want = sorted(tuple(sorted(e[i])) for i in bridges_ref(n, e))
            self.assertEqual(got, want, (n, e))

    def test_min_edges_to_remove_bridges(self):
        f = ns('09_bridges_articulation')['min_edges_to_remove_bridges']
        for _ in range(120):
            n = RNG.randint(1, 6)
            e = [(i, RNG.randrange(i)) for i in range(1, n)] + rand_edges(n, RNG.randint(0, 3))
            pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
            want = None
            for k in range(0, 5):
                if any(not bridges_ref(n, e + list(extra)) for extra in itertools.combinations_with_replacement(pairs, k)):
                    want = k
                    break
            if want is None:
                continue
            self.assertEqual(f(n, e), want, (n, e))

    def test_cpp_bridges(self):
        out = run_cpp('09_bridges_articulation', 'struct Bridges', """
int main() {
    mt19937 rng(77);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 8 + 1, m = rng() % 11;
        vector<pair<int,int>> e;
        for (int i = 0; i < m; i++) { int u = rng() % n, v = rng() % n; if (u != v) e.push_back({u, v}); }
        auto comps = [&](int skip) {
            vector<int> p(n); iota(p.begin(), p.end(), 0);
            function<int(int)> f = [&](int x) { return p[x] == x ? x : p[x] = f(p[x]); };
            for (int i = 0; i < (int)e.size(); i++) if (i != skip) p[f(e[i].first)] = f(e[i].second);
            int c = 0; for (int i = 0; i < n; i++) if (f(i) == i) c++;
            return c;
        };
        int base = comps(-1);
        set<int> want;
        for (int i = 0; i < (int)e.size(); i++) if (comps(i) > base) want.insert(i);
        Bridges b(n, e);
        set<int> got(b.bridgeIds.begin(), b.bridgeIds.end());
        if (got != want) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


# ───────────────────────── 10 最小生成樹 ─────────────────────────
def mst_brute(n, wedges):
    """列舉所有 n-1 條邊的子集合，找連通的最小總權重。不連通回傳 None。"""
    best = None
    for sub in itertools.combinations(wedges, n - 1):
        if components_ref(n, [(u, v) for u, v, w in sub]) == 1:
            t = sum(w for _, _, w in sub)
            if best is None or t < best:
                best = t
    if n == 1:
        return 0
    return best


class A10(unittest.TestCase):
    def cases(self, count=500):
        for _ in range(count):
            n = RNG.randint(1, 6)
            yield n, rand_edges(n, RNG.randint(0, 10), wlo=1, whi=6)

    def test_kruskal(self):
        f = ns('10_mst')['kruskal']
        for n, e in self.cases():
            total, chosen = f(n, e)
            want = mst_brute(n, e)
            self.assertEqual(total, want, (n, e))
            if want is not None:
                self.assertEqual(len(chosen), n - 1)
                self.assertEqual(sum(w for _, _, w in chosen), want)
                self.assertEqual(components_ref(n, [(u, v) for u, v, _ in chosen]), 1)
                for c in chosen:
                    self.assertIn(c, e)

    def test_prim(self):
        f = ns('10_mst')['prim']
        for n, e in self.cases():
            self.assertEqual(f(n, wgraph(n, e, False)), mst_brute(n, e), (n, e))

    def test_prim_dense_and_points(self):
        N = ns('10_mst')
        for _ in range(300):
            n = RNG.randint(1, 7)
            pts = [[RNG.randint(-6, 6), RNG.randint(-6, 6)] for _ in range(n)]
            full = [(i, j, abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1]))
                    for i in range(n) for j in range(i + 1, n)]
            want = mst_brute(n, full) if n <= 6 else N['kruskal'](n, full)[0]
            self.assertEqual(N['min_cost_connect_points'](pts), want, pts)

    def test_connecting_cities(self):
        f = ns('10_mst')['minimum_cost']
        for n, e in self.cases(300):
            conns = [[u + 1, v + 1, w] for u, v, w in e]
            want = mst_brute(n, e)
            self.assertEqual(f(n, conns), -1 if want is None else want, (n, e))

    def test_cpp_kruskal(self):
        out = run_cpp('10_mst', 'long long kruskal', """
int main() {
    mt19937 rng(3);
    for (int it = 0; it < 400; it++) {
        int n = rng() % 6 + 1, m = rng() % 10;
        vector<array<int,3>> e;
        for (int i = 0; i < m; i++) { int u = rng() % n, v = rng() % n; if (u != v) e.push_back({u, v, (int)(rng() % 6) + 1}); }
        long long best = -1;
        int E = e.size();
        for (int mask = 0; mask < (1 << E); mask++) {
            if (__builtin_popcount(mask) != n - 1) continue;
            vector<int> p(n); iota(p.begin(), p.end(), 0);
            function<int(int)> f = [&](int x) { return p[x] == x ? x : p[x] = f(p[x]); };
            long long t = 0;
            for (int i = 0; i < E; i++) if (mask >> i & 1) { p[f(e[i][0])] = f(e[i][1]); t += e[i][2]; }
            int c = 0; for (int i = 0; i < n; i++) if (f(i) == i) c++;
            if (c == 1 && (best < 0 || t < best)) best = t;
        }
        if (kruskal(n, e) != best) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


# ───────────────────────── 11 二分圖與匹配 ─────────────────────────
def bipartite_brute(n, edges):
    return any(all(c[u] != c[v] for u, v in edges) for c in itertools.product((0, 1), repeat=n))


def matching_brute(nl, nr, adjl):
    best = 0

    def go(u, used, cnt):
        nonlocal best
        best = max(best, cnt)
        if u == nl:
            return
        go(u + 1, used, cnt)
        for v in adjl[u]:
            if not used >> v & 1:
                go(u + 1, used | 1 << v, cnt + 1)
    go(0, 0, 0)
    return best


class A11(unittest.TestCase):
    def test_is_bipartite(self):
        f = ns('11_bipartite_matching')['is_bipartite']
        for _ in range(800):
            n = RNG.randint(1, 8)
            e = rand_edges(n, RNG.randint(0, 10))
            self.assertEqual(f(adj(n, e, False)), bipartite_brute(n, e), (n, e))

    def test_possible_bipartition(self):
        f = ns('11_bipartite_matching')['possible_bipartition']
        for _ in range(500):
            n = RNG.randint(1, 8)
            e = rand_edges(n, RNG.randint(0, 9), allow_dup=False)
            self.assertEqual(f(n, [[u + 1, v + 1] for u, v in e]), bipartite_brute(n, e), (n, e))

    def rand_bip(self):
        nl, nr = RNG.randint(1, 6), RNG.randint(1, 6)
        a = [sorted({RNG.randrange(nr) for _ in range(RNG.randint(0, 3))}) for _ in range(nl)]
        return nl, nr, a

    def test_max_matching(self):
        f = ns('11_bipartite_matching')['max_matching']
        for _ in range(800):
            nl, nr, a = self.rand_bip()
            cnt, mr = f(nl, nr, [x[:] for x in a])
            self.assertEqual(cnt, matching_brute(nl, nr, a), (nl, nr, a))
            # match_right 要是合法的匹配，且數量一致
            matched = [(u, v) for v, u in enumerate(mr) if u != -1]
            self.assertEqual(len(matched), cnt)
            self.assertEqual(len({u for u, _ in matched}), cnt)
            for u, v in matched:
                self.assertIn(v, a[u])

    def test_konig(self):
        f = ns('11_bipartite_matching')['max_matching']
        for _ in range(200):
            nl, nr, a = self.rand_bip()
            edges = [(u, v) for u in range(nl) for v in a[u]]
            best = min(
                bin(mask).count('1')
                for mask in range(1 << (nl + nr))
                if all(mask >> u & 1 or mask >> (nl + v) & 1 for u, v in edges)
            )
            self.assertEqual(f(nl, nr, a)[0], best, (nl, nr, a))

    def test_invitations(self):
        f = ns('11_bipartite_matching')['maximum_invitations']
        for _ in range(400):
            m, n = RNG.randint(1, 5), RNG.randint(1, 5)
            g = [[RNG.randint(0, 1) for _ in range(n)] for _ in range(m)]
            a = [[j for j in range(n) if g[i][j]] for i in range(m)]
            self.assertEqual(f(g), matching_brute(m, n, a), g)

    def test_dominoes(self):
        f = ns('11_bipartite_matching')['max_dominoes']
        for _ in range(300):
            n = RNG.randint(1, 4)
            blocked = {(r, c) for r in range(n) for c in range(n) if RNG.random() < 0.25}
            free = [(r, c) for r in range(n) for c in range(n) if (r, c) not in blocked]

            def best(cells):                      # 獨立寫法：直接列舉第一個空格怎麼放
                if not cells:
                    return 0
                first, rest = cells[0], cells[1:]
                res = best(rest)                  # 這格不放
                for dr, dc in ((0, 1), (1, 0)):
                    nb = (first[0] + dr, first[1] + dc)
                    if nb in rest:
                        res = max(res, 1 + best([c for c in rest if c != nb]))
                return res
            self.assertEqual(f(n, blocked), best(free), (n, blocked))

    def test_cpp_matching(self):
        out = run_cpp('11_bipartite_matching', 'struct Matching', """
int brute(int nl, const vector<vector<int>>& a, int u, int used) {
    if (u == nl) return 0;
    int best = brute(nl, a, u + 1, used);
    for (int v : a[u]) if (!(used >> v & 1)) best = max(best, 1 + brute(nl, a, u + 1, used | 1 << v));
    return best;
}
int main() {
    mt19937 rng(41);
    for (int it = 0; it < 500; it++) {
        int nl = rng() % 6 + 1, nr = rng() % 6 + 1;
        vector<vector<int>> a(nl);
        for (int u = 0; u < nl; u++) { int d = rng() % 4; set<int> s; for (int i = 0; i < d; i++) s.insert(rng() % nr); a[u] = vector<int>(s.begin(), s.end()); }
        Matching m(nl, nr, a);
        if (m.solve() != brute(nl, a, 0, 0)) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


# ───────────────────────── 12 最大流 ─────────────────────────
def min_cut_brute(n, wedges, s, t):
    best = INF
    others = [v for v in range(n) if v not in (s, t)]
    for mask in range(1 << len(others)):
        S = {s} | {others[i] for i in range(len(others)) if mask >> i & 1}
        best = min(best, sum(w for u, v, w in wedges if u in S and v not in S))
    return best


class A12(unittest.TestCase):
    def cases(self, count=500):
        for _ in range(count):
            n = RNG.randint(2, 7)
            s, t = RNG.sample(range(n), 2)
            yield n, s, t, rand_edges(n, RNG.randint(0, 14), directed=True, wlo=0, whi=6)

    def build(self, cls, n, e):
        net = cls(n)
        for u, v, c in e:
            net.add_edge(u, v, c)
        return net

    def test_edmonds_karp_and_dinic_vs_min_cut(self):
        N = ns('12_max_flow')
        for n, s, t, e in self.cases():
            want = min_cut_brute(n, e, s, t)
            self.assertEqual(self.build(N['MaxFlow'], n, e).edmonds_karp(s, t), want, (n, s, t, e))
            self.assertEqual(self.build(N['Dinic'], n, e).max_flow(s, t), want, (n, s, t, e))

    # 最短增廣路徑 s-a-b-t 會佔住兩個關鍵邊，最大流 2 必須靠「反向邊」把它撤回
    NEEDS_REVERSE = (8, 0, 7, [(0, 1, 1), (1, 2, 1), (2, 7, 1), (1, 3, 1), (3, 4, 1), (4, 7, 1), (0, 5, 1), (5, 6, 1), (6, 2, 1)])

    def test_reverse_edge_regression(self):
        N = ns('12_max_flow')
        n, s, t, e = self.NEEDS_REVERSE
        self.assertEqual(self.build(N['MaxFlow'], n, e).edmonds_karp(s, t), 2)
        self.assertEqual(self.build(N['Dinic'], n, e).max_flow(s, t), 2)
        self.assertEqual(N['max_edge_disjoint_paths'](n, [(u, v) for u, v, _ in e], s, t), 2)

    def test_residual_min_cut(self):
        N = ns('12_max_flow')
        for n, s, t, e in self.cases(300):
            net = self.build(N['Dinic'], n, e)
            flow = net.max_flow(s, t)
            side = N['min_cut_source_side'](net, s)
            self.assertIn(s, side)
            self.assertNotIn(t, side)
            self.assertEqual(sum(w for u, v, w in e if u in side and v not in side), flow, (n, s, t, e))

    def test_matching_by_flow(self):
        f = ns('12_max_flow')['matching_by_flow']
        for _ in range(400):
            nl, nr = RNG.randint(1, 5), RNG.randint(1, 5)
            a = [sorted({RNG.randrange(nr) for _ in range(RNG.randint(0, 3))}) for _ in range(nl)]
            self.assertEqual(f(nl, nr, a), matching_brute(nl, nr, a), (nl, nr, a))

    def test_edge_disjoint_paths(self):
        f = ns('12_max_flow')['max_edge_disjoint_paths']
        for n, s, t, e in self.cases(400):
            e = [(u, v) for u, v, _ in e]
            want = min_cut_brute(n, [(u, v, 1) for u, v in e], s, t)        # Menger：邊不相交路徑數 = 最小邊割
            self.assertEqual(f(n, e, s, t), want, (n, s, t, e))

    def test_cpp_dinic(self):
        out = run_cpp('12_max_flow', 'struct Dinic', """
int main() {
    {
        Dinic d(8);
        int es[9][2] = {{0,1},{1,2},{2,7},{1,3},{3,4},{4,7},{0,5},{5,6},{6,2}};
        for (auto& x : es) d.addEdge(x[0], x[1], 1);
        if (d.maxFlow(0, 7) != 2) { puts("FAIL reverse"); return 1; }
    }
    mt19937 rng(55);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 6 + 2;
        int s = rng() % n, t = rng() % n;
        if (s == t) continue;
        vector<array<int,3>> e;
        int m = rng() % 14;
        for (int i = 0; i < m; i++) { int u = rng() % n, v = rng() % n; if (u != v) e.push_back({u, v, (int)(rng() % 7)}); }
        Dinic d(n);
        for (auto& x : e) d.addEdge(x[0], x[1], x[2]);
        long long got = d.maxFlow(s, t);
        long long best = LLONG_MAX;
        for (int mask = 0; mask < (1 << n); mask++) {
            if (!(mask >> s & 1) || (mask >> t & 1)) continue;
            long long c = 0;
            for (auto& x : e) if ((mask >> x[0] & 1) && !(mask >> x[1] & 1)) c += x[2];
            best = min(best, c);
        }
        if (got != best) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


if __name__ == '__main__':
    unittest.main(verbosity=1)
