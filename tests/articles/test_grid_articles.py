"""
第 7 章（網格圖）文章的驗證：python3 tests/articles/test_grid_articles.py

做法和 test_graph_articles.py 相同：
1. 文章裡的 ```python 區塊依序執行（整篇共用命名空間）。
2. 每個函式用「寫法不同」的參考解（暴力列舉、逐步鬆弛、遞迴）在隨機小網格上對照。
3. 檢查前置資料、站內連結、<graph-viz> id。
4. 有 g++ 時編譯 ```cpp 區塊，並對照測試關鍵模板。

文章在 articles/07/。環境變數 ARTICLES_DIR 可指到別的資料夾（開發時用），ARTICLES_DIR_08 指到第 8 章。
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
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ART = os.environ.get('ARTICLES_DIR') or os.path.join(ROOT, 'src', 'content', 'articles', '07')
ART08 = os.environ.get('ARTICLES_DIR_08') or os.path.join(ROOT, 'src', 'content', 'articles', '08')
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'generate'))
INF = float('inf')
RNG = random.Random(7070)
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def read(name):
    with open(os.path.join(ART, name + '.md'), encoding='utf8') as f:
        return f.read()


def split_front(text):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    return (m.group(1), text[m.end():]) if m else ('', text)


def blocks(name, lang):
    return re.findall(r'```' + lang + r'\n(.*?)```', split_front(read(name))[1], re.S)


_ns = {}


def ns(name):
    if name not in _ns:
        env = {'__name__': f'article_{name}'}
        for i, code in enumerate(blocks(name, 'python')):
            try:
                exec(compile(code, f'{name}#python{i + 1}', 'exec'), env)
            except Exception as e:  # noqa: BLE001
                raise AssertionError(f'{name} 的第 {i + 1} 個 python 區塊執行失敗：{e!r}') from e
        _ns[name] = env
    return _ns[name]


def article_names():
    return sorted(f[:-3] for f in os.listdir(ART) if f.endswith('.md') and not f.startswith('Config'))


GXX = shutil.which('g++')


def run_cpp(name, needle, main_code):
    if not GXX:
        raise unittest.SkipTest('找不到 g++')
    src = [b for b in blocks(name, 'cpp') if needle in b]
    assert src, f'{name} 找不到含 {needle!r} 的 cpp 區塊'
    code = '#include <bits/stdc++.h>\nusing namespace std;\n' + '\n'.join(src) + '\n' + main_code
    with tempfile.TemporaryDirectory() as d:
        cpp, exe = os.path.join(d, 't.cpp'), os.path.join(d, 't')
        with open(cpp, 'w', encoding='utf8') as f:
            f.write(code)
        r = subprocess.run([GXX, '-std=c++17', '-O1', '-Wall', '-o', exe, cpp], capture_output=True, text=True)
        assert r.returncode == 0, f'{name} 的 C++ 編譯失敗：\n{r.stderr[:2000]}'
        r = subprocess.run([exe], capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, f'{name} 的 C++ 測試執行失敗：{r.stderr[:500]}'
        return r.stdout


class CppCompiles(unittest.TestCase):
    def test_every_cpp_block_compiles(self):
        if not GXX:
            self.skipTest('找不到 g++')
        for name in article_names():
            for i, b in enumerate(blocks(name, 'cpp')):
                defines = re.search(r'^\s*(struct|class|int|long|vector|bool|void|auto|static|template|double|string|pair|array|const)\b.*[({=;]\s*$', b, re.M)
                body = b if (defines and re.search(r'^\w[^\n]*\)\s*\{\s*$', b, re.M)) else 'void snippet(int rows = 3, int cols = 3, int r = 0, int c = 0) {\n' + b + '\n}\n'
                code = '#include <bits/stdc++.h>\nusing namespace std;\n' + body + '\nint main() {}\n'
                with tempfile.TemporaryDirectory() as d:
                    cpp = os.path.join(d, 't.cpp')
                    with open(cpp, 'w', encoding='utf8') as f:
                        f.write(code)
                    r = subprocess.run([GXX, '-std=c++17', '-fsyntax-only', cpp], capture_output=True, text=True)
                    self.assertEqual(r.returncode, 0, f'{name} 第 {i + 1} 個 cpp 區塊編譯失敗：\n{r.stderr[:1500]}')


class Format(unittest.TestCase):
    def test_front_matter(self):
        orders = set()
        for name in article_names():
            front, _ = split_front(read(name))
            for key in ('title', 'order', 'description', 'tags', 'date', 'draft'):
                self.assertRegex(front, rf'(?m)^{key}:', f'{name} 缺少 {key}')
            order = int(re.search(r'(?m)^order:\s*(\d+)', front).group(1))
            self.assertNotIn(order, orders)
            orders.add(order)
            self.assertEqual(f'{order:02d}', name[:2])
            title = re.search(r'(?m)^title:\s*(.+)$', front).group(1)
            self.assertTrue(title.startswith(f'07-{order}.'), title)

    def test_internal_links_exist(self):
        mine = set(article_names())
        other = {f[:-3] for f in os.listdir(ART08) if f.endswith('.md')} if os.path.isdir(ART08) else set()
        nav_path = os.path.join(ROOT, 'src', 'data', 'patterns', 'nav.json')
        lessons, topics = set(), set()
        if os.path.exists(nav_path):
            nav = json.load(open(nav_path, encoding='utf8'))
            for st in nav['stages']:
                for node in st['nodes']:
                    if node['topic']:
                        topics.add(node['topic'])
                    lessons.update(x['id'] for x in node['lessons'])
        for name in article_names():
            for href in re.findall(r'\]\((/[^)\s]+)\)', read(name)):
                m = re.fullmatch(r'/articles/(\d\d)/([\w-]+)', href)
                if m:
                    pool = mine if m.group(1) == '07' else other
                    if m.group(1) in ('07', '08') and pool:
                        self.assertIn(m.group(2), pool, f'{name} 連到不存在的文章 {href}')
                    continue
                m = re.fullmatch(r'/patterns/topic/([\w-]+)', href)
                if m and topics:
                    self.assertIn(m.group(1), topics, f'{name}: {href}')
                    continue
                m = re.fullmatch(r'/patterns/([\w-]+)', href)
                if m and lessons:
                    self.assertIn(m.group(1), lessons, f'{name}: {href}')

    def test_graph_viz_ids_exist(self):
        import gen_graph_viz as G
        known = {g().id for g in G.GENERATORS}
        for name in article_names():
            for i in re.findall(r'<graph-viz data-id="([^"]+)"></graph-viz>', read(name)):
                self.assertIn(i, known, f'{name} 使用了不存在的演示 {i}')

    def test_not_too_short(self):
        for name in article_names():
            self.assertGreater(len(read(name)), 1500, name)


# ───────────────────────── 隨機網格與參考工具 ─────────────────────────
def rand_grid(chars, rmin=1, rmax=5, cmin=1, cmax=5, square=False):
    r = RNG.randint(rmin, rmax)
    c = r if square else RNG.randint(cmin, cmax)
    return [[RNG.choice(chars) for _ in range(c)] for _ in range(r)]


def cells(g):
    return [(r, c) for r in range(len(g)) for c in range(len(g[0]))]


def nbrs(g, r, c):
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(g) and 0 <= nc < len(g[0]):
            yield nr, nc


def components(g, same):
    """參考：遞迴找連通區域。回傳區域列表（每個是座標集合）。"""
    seen, out = set(), []

    def go(r, c, acc):
        if (r, c) in seen or not same(g[r][c]):
            return
        seen.add((r, c))
        acc.add((r, c))
        for n in nbrs(g, r, c):
            go(*n, acc)
    for r, c in cells(g):
        if (r, c) not in seen and same(g[r][c]):
            acc = set()
            go(r, c, acc)
            out.append(acc)
    return out


def relax(g, sources, cost, allowed=lambda r, c: True):
    """參考：不斷鬆弛直到穩定（Bellman 式），cost(r, c) 是「走進這格」的成本。"""
    d = {p: 0 for p in sources}
    changed = True
    while changed:
        changed = False
        for p, v in list(d.items()):
            for n in nbrs(g, *p):
                if allowed(*n) and v + cost(*n) < d.get(n, INF):
                    d[n] = v + cost(*n)
                    changed = True
    return d


class A00(unittest.TestCase):
    def test_neighbors(self):
        f = ns('00_introduction')['neighbors']
        for _ in range(200):
            g = rand_grid('0')
            r, c = RNG.randrange(len(g)), RNG.randrange(len(g[0]))
            self.assertEqual(sorted(f(r, c, len(g), len(g[0]))), sorted(nbrs(g, r, c)))
        self.assertEqual(len(list(f(1, 1, 3, 3, ns('00_introduction')['DIRS8']))), 8)
        self.assertEqual(sorted(f(0, 0, 1, 1)), [])

    def test_region_size(self):
        f = ns('00_introduction')['region_size']
        for _ in range(300):
            g = rand_grid('01')
            g = [[str(v) for v in row] for row in g]
            comps = components(g, lambda v: v == '1')
            for r, c in cells(g):
                want = next((len(x) for x in comps if (r, c) in x), 0)
                self.assertEqual(f(g, r, c), want, g)

    def test_grid_distances(self):
        f = ns('00_introduction')['grid_distances']
        for _ in range(300):
            g = rand_grid('.#..')
            start = (RNG.randrange(len(g)), RNG.randrange(len(g[0])))
            if g[start[0]][start[1]] == '#':
                continue
            ref = relax(g, [start], lambda r, c: 1, lambda r, c: g[r][c] != '#')
            got = f(g, start)
            for r, c in cells(g):
                self.assertEqual(got[r][c], ref.get((r, c), -1), (g, start))


class A01(unittest.TestCase):
    def test_flood_fill(self):
        f = ns('01_dfs_bfs_basics')['flood_fill']
        for _ in range(400):
            g = rand_grid([0, 1, 2], 1, 5, 1, 5)
            sr, sc = RNG.randrange(len(g)), RNG.randrange(len(g[0]))
            color = RNG.randint(0, 3)
            orig = [row[:] for row in g]
            got = f(g, sr, sc, color)
            region = next(x for x in components(g, lambda v: v == g[sr][sc]) if (sr, sc) in x)
            want = [[color if (r, c) in region else g[r][c] for c in range(len(g[0]))] for r in range(len(g))]
            self.assertEqual(got, want, (orig, sr, sc, color))
            self.assertEqual(g, orig, '不應該修改輸入')

    def test_num_islands_and_area(self):
        N = ns('01_dfs_bfs_basics')
        for _ in range(500):
            g = rand_grid('01')
            comps = components(g, lambda v: v == '1')
            self.assertEqual(N['num_islands']([row[:] for row in g]), len(comps), g)
            gi = [[int(v) for v in row] for row in g]
            self.assertEqual(N['max_area_of_island'](gi), max((len(x) for x in comps), default=0), g)

    def test_surrounded_regions(self):
        f = ns('01_dfs_bfs_basics')['solve']
        for _ in range(500):
            g = rand_grid('XO')
            border = lambda r, c: r in (0, len(g) - 1) or c in (0, len(g[0]) - 1)  # noqa: E731
            want = [row[:] for row in g]
            for comp in components(g, lambda v: v == 'O'):
                if not any(border(r, c) for r, c in comp):
                    for r, c in comp:
                        want[r][c] = 'X'
            got = [row[:] for row in g]
            f(got)
            self.assertEqual(got, want, g)

    def test_closed_island(self):
        f = ns('01_dfs_bfs_basics')['closed_island']
        for _ in range(500):
            g = rand_grid([0, 1], 1, 6, 1, 6)
            border = lambda r, c: r in (0, len(g) - 1) or c in (0, len(g[0]) - 1)  # noqa: E731
            want = sum(1 for comp in components(g, lambda v: v == 0) if not any(border(r, c) for r, c in comp))
            self.assertEqual(f([row[:] for row in g]), want, g)

    def test_pacific_atlantic(self):
        f = ns('01_dfs_bfs_basics')['pacific_atlantic']
        for _ in range(400):
            g = rand_grid(list(range(1, 5)))
            rows, cols = len(g), len(g[0])

            def flows(start):
                seen, st = {start}, [start]
                while st:
                    p = st.pop()
                    for n in nbrs(g, *p):
                        if n not in seen and g[n[0]][n[1]] <= g[p[0]][p[1]]:
                            seen.add(n)
                            st.append(n)
                return any(r == 0 or c == 0 for r, c in seen), any(r == rows - 1 or c == cols - 1 for r, c in seen)
            want = sorted([r, c] for r, c in cells(g) if all(flows((r, c))))
            self.assertEqual(f(g), want, g)


class A02(unittest.TestCase):
    def exist_ref(self, board, word):
        def go(p, i, used):
            if board[p[0]][p[1]] != word[i]:
                return False
            if i == len(word) - 1:
                return True
            return any(n not in used and go(n, i + 1, used | {p}) for n in nbrs(board, *p))
        return any(go(p, 0, frozenset()) for p in cells(board))

    def test_exist(self):
        f = ns('02_backtracking')['exist']
        for _ in range(600):
            b = rand_grid('ab', 1, 4, 1, 4)
            w = ''.join(RNG.choice('ab') for _ in range(RNG.randint(1, 6)))
            orig = [row[:] for row in b]
            self.assertEqual(f(b, w), self.exist_ref(orig, w), (orig, w))
            self.assertEqual(b, orig, '搜尋後必須把棋盤還原')

    def test_find_words(self):
        f = ns('02_backtracking')['find_words']
        for _ in range(400):
            b = rand_grid('abc', 1, 4, 1, 4)
            words = list({''.join(RNG.choice('abc') for _ in range(RNG.randint(1, 4))) for _ in range(RNG.randint(1, 6))})
            orig = [row[:] for row in b]
            got = f(b, words)
            self.assertEqual(sorted(got), sorted(w for w in words if self.exist_ref(orig, w)), (orig, words))
            self.assertEqual(b, orig)

    def test_unique_paths_iii(self):
        f = ns('02_backtracking')['unique_paths_iii']
        for _ in range(400):
            rows, cols = RNG.randint(1, 3), RNG.randint(2, 4)
            g = [[RNG.choice([0, 0, 0, -1]) for _ in range(cols)] for _ in range(rows)]
            cs = cells(g)
            a, b = RNG.sample(cs, 2)
            g[a[0]][a[1]], g[b[0]][b[1]] = 1, 2
            empties = [p for p in cs if g[p[0]][p[1]] == 0]
            want = 0
            for perm in itertools.permutations(empties):          # 暴力：所有空格的排列
                path = [a, *perm, b]
                if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) == 1 for p, q in zip(path, path[1:])):
                    want += 1
            orig = [row[:] for row in g]
            self.assertEqual(f(g), want, orig)
            self.assertEqual(g, orig)

    def test_cpp_word_search(self):
        out = run_cpp('02_backtracking', 'bool exist', """
bool ref(vector<vector<char>>& b, const string& w, int r, int c, int i, vector<vector<int>>& used) {
    if (b[r][c] != w[i]) return false;
    if (i == (int)w.size() - 1) return true;
    used[r][c] = 1;
    const int dr[4] = {1, -1, 0, 0}, dc[4] = {0, 0, 1, -1};
    bool ok = false;
    for (int k = 0; k < 4 && !ok; k++) {
        int nr = r + dr[k], nc = c + dc[k];
        if (nr >= 0 && nr < (int)b.size() && nc >= 0 && nc < (int)b[0].size() && !used[nr][nc]) ok = ref(b, w, nr, nc, i + 1, used);
    }
    used[r][c] = 0;
    return ok;
}
int main() {
    mt19937 rng(8);
    for (int it = 0; it < 600; it++) {
        int R = rng() % 4 + 1, C = rng() % 4 + 1;
        vector<vector<char>> b(R, vector<char>(C));
        for (auto& row : b) for (auto& ch : row) ch = 'a' + rng() % 2;
        string w; int L = rng() % 6 + 1; for (int i = 0; i < L; i++) w += 'a' + rng() % 2;
        bool want = false;
        vector<vector<int>> used(R, vector<int>(C, 0));
        for (int r = 0; r < R; r++) for (int c = 0; c < C; c++) if (ref(b, w, r, c, 0, used)) want = true;
        auto copy = b;
        if (exist(copy, w) != want || copy != b) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A03(unittest.TestCase):
    def test_update_matrix(self):
        f = ns('03_multi_source_bfs')['update_matrix']
        for _ in range(400):
            g = rand_grid([0, 1, 1])
            zeros = [p for p in cells(g) if g[p[0]][p[1]] == 0]
            if not zeros:
                continue
            ref = relax(g, zeros, lambda r, c: 1)
            got = f(g)
            for r, c in cells(g):
                self.assertEqual(got[r][c], ref.get((r, c), 0), g)

    def test_multi_source_with_blocks(self):
        f = ns('03_multi_source_bfs')['multi_source_distance']
        for _ in range(300):
            g = rand_grid('.#*')
            src = [p for p in cells(g) if g[p[0]][p[1]] == '*']
            if not src:
                continue
            ref = relax(g, src, lambda r, c: 1, lambda r, c: g[r][c] != '#')
            got = f(len(g), len(g[0]), src, lambda r, c: g[r][c] == '#')
            for r, c in cells(g):
                self.assertEqual(got[r][c], ref.get((r, c), -1), g)

    def test_walls_and_gates(self):
        f = ns('03_multi_source_bfs')['walls_and_gates']
        BIG = 2147483647
        for _ in range(400):
            g = rand_grid([-1, 0, BIG, BIG])
            gates = [p for p in cells(g) if g[p[0]][p[1]] == 0]
            ref = relax(g, gates, lambda r, c: 1, lambda r, c: g[r][c] != -1)
            want = [[(ref.get((r, c), BIG) if g[r][c] != -1 else -1) for c in range(len(g[0]))] for r in range(len(g))]
            got = [row[:] for row in g]
            f(got)
            self.assertEqual(got, want, g)

    def test_max_distance(self):
        f = ns('03_multi_source_bfs')['max_distance']
        for _ in range(400):
            g = rand_grid([0, 1], 1, 5, 1, 5, square=True)
            land = [p for p in cells(g) if g[p[0]][p[1]] == 1]
            water = [p for p in cells(g) if g[p[0]][p[1]] == 0]
            want = -1 if not land or not water else max(min(abs(a - c) + abs(b - d) for c, d in land) for a, b in water)
            self.assertEqual(f(g), want, g)

    def test_shortest_bridge(self):
        f = ns('03_multi_source_bfs')['shortest_bridge']
        done = 0
        while done < 300:
            g = rand_grid([0, 0, 1], 2, 5, 2, 5, square=True)
            comps = components(g, lambda v: v == 1)
            if len(comps) != 2:
                continue
            done += 1
            a = comps[0]
            d = relax(g, list(a), lambda r, c: 1 if g[r][c] == 0 else 0)
            want = min(d[p] for p in comps[1])
            self.assertEqual(f([row[:] for row in g]), want, g)

    def test_sliding_puzzle(self):
        f = ns('03_multi_source_bfs')['sliding_puzzle']
        goal = (1, 2, 3, 4, 5, 0)
        adj = {0: (1, 3), 1: (0, 2, 4), 2: (1, 5), 3: (0, 4), 4: (1, 3, 5), 5: (2, 4)}
        dist, q = {goal: 0}, deque([goal])
        while q:                                              # 從目標倒著做 BFS，得到每個狀態到目標的距離
            s = q.popleft()
            z = s.index(0)
            for j in adj[z]:
                t = list(s)
                t[z], t[j] = t[j], t[z]
                t = tuple(t)
                if t not in dist:
                    dist[t] = dist[s] + 1
                    q.append(t)
        self.assertEqual(len(dist), 360)                      # 只有一半的排列有解
        for perm in itertools.permutations(range(6)):
            self.assertEqual(f([list(perm[:3]), list(perm[3:])]), dist.get(perm, -1), perm)

    def test_open_lock(self):
        f = ns('03_multi_source_bfs')['open_lock']
        self.assertEqual(f(["0201", "0101", "0102", "1212", "2002"], "0202"), 6)
        self.assertEqual(f(["8888"], "0009"), 1)
        self.assertEqual(f(["0000"], "8888"), -1)
        self.assertEqual(f([], "0000"), 0)
        self.assertEqual(f(["8887", "8889", "8878", "8898", "8788", "8988", "7888", "9888"], "8888"), -1)
        for _ in range(60):
            dead = list({''.join(RNG.choice('0123456789') for _ in range(4)) for _ in range(RNG.randint(0, 400))})
            target = ''.join(RNG.choice('0123456789') for _ in range(4))
            deadset = set(dead)
            if '0000' in deadset:
                want = -1
            else:
                d, q = {'0000': 0}, deque(['0000'])
                while q:
                    s = q.popleft()
                    for i in range(4):
                        for st in (1, -1):
                            t = s[:i] + str((int(s[i]) + st) % 10) + s[i + 1:]
                            if t not in d and t not in deadset:
                                d[t] = d[s] + 1
                                q.append(t)
                want = d.get(target, -1) if target not in deadset else -1
            self.assertEqual(f(dead, target), want, (len(dead), target))


class A04(unittest.TestCase):
    def minimax_ref(self, g):
        d = {(0, 0): g[0][0]}
        changed = True
        while changed:
            changed = False
            for p, v in list(d.items()):
                for n in nbrs(g, *p):
                    nv = max(v, g[n[0]][n[1]])
                    if nv < d.get(n, INF):
                        d[n] = nv
                        changed = True
        return d[(len(g) - 1, len(g[0]) - 1)]

    def test_swim(self):
        N = ns('04_shortest_path')
        for _ in range(500):
            n = RNG.randint(1, 5)
            vals = list(range(n * n))
            RNG.shuffle(vals)
            g = [vals[i * n:(i + 1) * n] for i in range(n)]
            want = self.minimax_ref(g)
            self.assertEqual(N['swim_in_water'](g), want, g)
            self.assertEqual(N['swim_in_water_binary'](g), want, g)

    def test_effort(self):
        f = ns('04_shortest_path')['minimum_effort_binary']
        for _ in range(500):
            g = rand_grid(list(range(1, 10)))
            d = {(0, 0): 0}
            changed = True
            while changed:
                changed = False
                for p, v in list(d.items()):
                    for n in nbrs(g, *p):
                        nv = max(v, abs(g[n[0]][n[1]] - g[p[0]][p[1]]))
                        if nv < d.get(n, INF):
                            d[n] = nv
                            changed = True
            self.assertEqual(f(g), d[(len(g) - 1, len(g[0]) - 1)], g)

    def test_maximum_minimum_path(self):
        f = ns('04_shortest_path')['maximum_minimum_path']
        for _ in range(500):
            g = rand_grid(list(range(0, 10)))
            d = {(0, 0): g[0][0]}
            changed = True
            while changed:
                changed = False
                for p, v in list(d.items()):
                    for n in nbrs(g, *p):
                        nv = min(v, g[n[0]][n[1]])
                        if nv > d.get(n, -1):
                            d[n] = nv
                            changed = True
            self.assertEqual(f(g), d[(len(g) - 1, len(g[0]) - 1)], g)

    def test_minimum_obstacles(self):
        f = ns('04_shortest_path')['minimum_obstacles']
        for _ in range(500):
            g = rand_grid([0, 0, 1])
            g[0][0] = g[-1][-1] = 0
            ref = relax(g, [(0, 0)], lambda r, c: g[r][c])
            self.assertEqual(f(g), ref[(len(g) - 1, len(g[0]) - 1)], g)

    def test_obstacle_elimination(self):
        f = ns('04_shortest_path')['shortest_path_obstacles']
        for _ in range(500):
            g = rand_grid([0, 0, 1])
            g[0][0] = g[-1][-1] = 0
            k = RNG.randint(0, 4)
            # 參考：(位置, 已拆數) 狀態上逐步鬆弛
            d = {(0, 0, 0): 0}
            changed = True
            while changed:
                changed = False
                for (r, c, used), v in list(d.items()):
                    for nr, nc in nbrs(g, r, c):
                        nu = used + g[nr][nc]
                        if nu <= k and v + 1 < d.get((nr, nc, nu), INF):
                            d[(nr, nc, nu)] = v + 1
                            changed = True
            tr, tc = len(g) - 1, len(g[0]) - 1
            best = min([v for (r, c, u), v in d.items() if (r, c) == (tr, tc)], default=INF)
            self.assertEqual(f([row[:] for row in g], k), -1 if best == INF else best, (g, k))


if __name__ == '__main__':
    unittest.main(verbosity=1)
