"""
文章程式碼測試的共用工具（各章的 test_chNN_articles.py 都用它）。

做法：
1. 把文章裡的 ```python 區塊依序執行（整篇共用一個命名空間），確保文章裡的程式碼真的跑得起來。
2. 各章的測試用「和文章寫法不同」的參考解（暴力列舉、定義直接翻譯）在隨機小測資上對照。
3. 格式檢查：前置資料、站內連結（文章、技巧課程）、<graph-viz>／<array-viz> 的 id 是否存在。
4. 有 g++ 時，把 ```cpp 區塊逐一做語法檢查；關鍵模板另外編譯執行對照。

環境變數 ARTICLES_ROOT 可以把 src/content/articles/ 指到別的資料夾（開發時用）。
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ARTICLES = os.environ.get('ARTICLES_ROOT') or os.path.join(ROOT, 'src', 'content', 'articles')
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'generate'))
INF = float('inf')
GXX = shutil.which('g++')


def chapter_dir(ch):
    return os.path.join(ARTICLES, ch)


def article_names(ch):
    return sorted(f[:-3] for f in os.listdir(chapter_dir(ch)) if f.endswith('.md') and not f.startswith('Config'))


def read(ch, name):
    with open(os.path.join(chapter_dir(ch), name + '.md'), encoding='utf8') as f:
        return f.read()


def split_front(text):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    return (m.group(1), text[m.end():]) if m else ('', text)


def blocks(ch, name, lang):
    return re.findall(r'```' + lang + r'\n(.*?)```', split_front(read(ch, name))[1], re.S)


_ns_cache = {}


def ns(ch, name):
    """執行文章裡所有 python 區塊，回傳命名空間（每篇只執行一次）。"""
    key = (ch, name)
    if key not in _ns_cache:
        env = {'__name__': f'article_{ch}_{name}'}
        for i, code in enumerate(blocks(ch, name, 'python')):
            try:
                exec(compile(code, f'{ch}/{name}#python{i + 1}', 'exec'), env)
            except Exception as e:  # noqa: BLE001
                raise AssertionError(f'{ch}/{name} 的第 {i + 1} 個 python 區塊執行失敗：{e!r}') from e
        _ns_cache[key] = env
    return _ns_cache[key]


def run_cpp(ch, name, needle, main_code, timeout=60):
    """找出含 needle（字串或多個字串）的 cpp 區塊，加上標頭與 main_code 後編譯執行，回傳 stdout。"""
    if not GXX:
        raise unittest.SkipTest('找不到 g++，略過 C++ 測試')
    needles = needle if isinstance(needle, (list, tuple)) else [needle]
    src = [b for b in blocks(ch, name, 'cpp') if any(x in b for x in needles)]
    assert src, f'{ch}/{name} 找不到含 {needle!r} 的 cpp 區塊'
    code = '#include <bits/stdc++.h>\nusing namespace std;\n' + '\n'.join(src) + '\n' + main_code
    with tempfile.TemporaryDirectory() as d:
        cpp, exe = os.path.join(d, 't.cpp'), os.path.join(d, 't')
        with open(cpp, 'w', encoding='utf8') as f:
            f.write(code)
        r = subprocess.run([GXX, '-std=c++17', '-O1', '-Wall', '-o', exe, cpp], capture_output=True, text=True)
        assert r.returncode == 0, f'{ch}/{name} 的 C++ 編譯失敗：\n{r.stderr[:2000]}'
        r = subprocess.run([exe], capture_output=True, text=True, timeout=timeout)
        assert r.returncode == 0, f'{ch}/{name} 的 C++ 測試執行失敗：{r.stderr[:500]}'
        return r.stdout


def cpp_syntax_ok(code):
    with tempfile.TemporaryDirectory() as d:
        cpp = os.path.join(d, 't.cpp')
        with open(cpp, 'w', encoding='utf8') as f:
            f.write(code)
        r = subprocess.run([GXX, '-std=c++17', '-fsyntax-only', cpp], capture_output=True, text=True)
        return r.returncode == 0, r.stderr


def wrap_cpp_block(b):
    """有頂層定義（函式、struct、class）的區塊直接編譯；只有幾行語句的片段包進函式裡。
    片段要用到的常見變數（n、nums、s…）事先宣告好。區塊第一行寫 `// snippet` 可以強制包進函式。"""
    top_level = re.search(r'^(template\s*<|struct\s|class\s|[\w:<>,\s\*&]+\s[\w:~]+\s*\([^;]*\)\s*(const\s*)?\{\s*(//.*)?$)', b, re.M)
    if top_level and not b.lstrip().startswith('// snippet'):
        return b
    return ('void snippet_(int n, int m, int k, int target, vector<int>& nums, vector<vector<int>>& grid, '
            'string& s, string& t) {\n' + b + '\n}\n')


def make_common_tests(ch, prefix=None):
    """產生每章都要有的格式測試與 C++ 語法測試。prefix 是標題開頭，例如 '03'。"""
    prefix = prefix or ch

    class CppCompiles(unittest.TestCase):
        def test_every_cpp_block_compiles(self):
            if not GXX:
                self.skipTest('找不到 g++')
            for name in article_names(ch):
                for i, b in enumerate(blocks(ch, name, 'cpp')):
                    code = '#include <bits/stdc++.h>\nusing namespace std;\n' + wrap_cpp_block(b) + '\nint main() {}\n'
                    ok, err = cpp_syntax_ok(code)
                    self.assertTrue(ok, f'{ch}/{name} 第 {i + 1} 個 cpp 區塊編譯失敗：\n{err[:1500]}')

    class Format(unittest.TestCase):
        def test_front_matter(self):
            orders = set()
            for name in article_names(ch):
                front, _ = split_front(read(ch, name))
                for key in ('title', 'order', 'description', 'tags', 'date', 'draft'):
                    self.assertRegex(front, rf'(?m)^{key}:', f'{name} 缺少 {key}')
                order = int(re.search(r'(?m)^order:\s*(\d+)', front).group(1))
                self.assertNotIn(order, orders, f'{name} 的 order 重複')
                orders.add(order)
                self.assertEqual(f'{order:02d}', name[:2], f'{name} 的檔名編號和 order 不一致')
                title = re.search(r'(?m)^title:\s*(.+)$', front).group(1).strip('\'"')
                self.assertTrue(title.startswith(f'{prefix}-{order}.'), f'{name} 的標題要以 {prefix}-{order}. 開頭：{title}')

        def test_internal_links_exist(self):
            nav_path = os.path.join(ROOT, 'src', 'data', 'patterns', 'nav.json')
            lessons, topics = set(), set()
            if os.path.exists(nav_path):
                nav = json.load(open(nav_path, encoding='utf8'))
                for st in nav['stages']:
                    for node in st['nodes']:
                        if node['topic']:
                            topics.add(node['topic'])
                        lessons.update(x['id'] for x in node['lessons'])
            for name in article_names(ch):
                for href in re.findall(r'\]\((/[^)\s]+)\)', read(ch, name)):
                    href = href.split('#')[0]
                    m = re.fullmatch(r'/articles/(\d\d)/([\w-]+)', href)
                    if m:
                        path = os.path.join(ARTICLES, m.group(1), m.group(2) + '.md')
                        self.assertTrue(os.path.exists(path), f'{ch}/{name} 連到不存在的文章 {href}')
                        continue
                    m = re.fullmatch(r'/patterns/topic/([\w-]+)', href)
                    if m and topics:
                        self.assertIn(m.group(1), topics, f'{ch}/{name} 連到不存在的主題 {href}')
                        continue
                    m = re.fullmatch(r'/patterns/([\w-]+)', href)
                    if m and lessons:
                        self.assertIn(m.group(1), lessons, f'{ch}/{name} 連到不存在的課程 {href}')

        def test_viz_ids_exist(self):
            import gen_graph_viz as G
            graph_ids = {g().id for g in G.GENERATORS}
            import gen_array_viz  # noqa: F401
            from array_viz.core import SCENARIOS
            array_ids = {f().id for f in SCENARIOS}
            for name in article_names(ch):
                text = read(ch, name)
                for i in re.findall(r'<graph-viz data-id="([^"]+)"></graph-viz>', text):
                    self.assertIn(i, graph_ids, f'{ch}/{name} 使用了不存在的圖演示 {i}')
                for i in re.findall(r'<array-viz data-id="([^"]+)"></array-viz>', text):
                    self.assertIn(i, array_ids, f'{ch}/{name} 使用了不存在的陣列演示 {i}')

        def test_not_too_short(self):
            for name in article_names(ch):
                self.assertGreater(len(read(ch, name)), 1500, f'{ch}/{name} 內容太短')

    return CppCompiles, Format


def rng(seed):
    return random.Random(seed)
