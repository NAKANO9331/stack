"""第 6 章（堆疊與佇列）文章程式碼的驗證：python3 tests/articles/test_ch06_articles.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '06'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(606)


def ns(name):
    return _ns(CH, name)


def rl(lo=-5, hi=9, nmin=1, nmax=9):
    return [RNG.randint(lo, hi) for _ in range(RNG.randint(nmin, nmax))]


def rand_tree(TreeNode, n, bst=False):
    if n == 0:
        return None, []
    vals = sorted(RNG.sample(range(100), n)) if bst else [RNG.randint(0, 9) for _ in range(n)]

    def build(lo, hi):
        if lo > hi:
            return None
        mid = RNG.randint(lo, hi)
        node = TreeNode(vals[mid])
        node.left = build(lo, mid - 1)
        node.right = build(mid + 1, hi)
        return node
    return build(0, n - 1), vals


def rec_orders(root):
    pre, ino, post = [], [], []

    def go(n):
        if not n:
            return
        pre.append(n.val)
        go(n.left)
        ino.append(n.val)
        go(n.right)
        post.append(n.val)
    go(root)
    return pre, ino, post


class A00(unittest.TestCase):
    def test_parentheses(self):
        f = ns('00_introduction')['is_valid']
        for _ in range(800):
            s = ''.join(RNG.choice('()[]{}') for _ in range(RNG.randint(0, 8)))
            t = s
            while any(p in t for p in ('()', '[]', '{}')):
                for p in ('()', '[]', '{}'):
                    t = t.replace(p, '')
            self.assertEqual(f(s), t == '', s)

    def test_rpn(self):
        f = ns('00_introduction')['eval_rpn']
        for _ in range(500):
            # 隨機產生運算式樹，同時算出向零取整的參考答案
            def gen(d):
                if d == 0 or RNG.random() < 0.3:
                    v = RNG.randint(-9, 9)
                    return [str(v)], v
                lt, lv = gen(d - 1)
                rt, rv = gen(d - 1)
                op = RNG.choice('+-*/')
                if op == '/' and rv == 0:
                    op = '+'
                v = {'+': lv + rv, '-': lv - rv, '*': lv * rv}.get(op)
                if op == '/':
                    q = abs(lv) // abs(rv)
                    v = q if (lv >= 0) == (rv > 0) else -q
                return lt + rt + [op], v
            toks, v = gen(3)
            self.assertEqual(f(toks), v, toks)

    def test_path_decode_counter(self):
        import posixpath
        N = ns('00_introduction')
        for _ in range(500):
            parts = [RNG.choice(['a', 'b', '.', '..', '', 'cc']) for _ in range(RNG.randint(1, 7))]
            p = '/' + '/'.join(parts)
            want = posixpath.normpath(p)
            want = '/' + want.lstrip('/')                      # normpath 保留 "//" 開頭，題目不保留
            self.assertEqual(N['simplify_path'](p), want, p)
        cases = {'3[a]2[bc]': 'aaabcbc', '3[a2[c]]': 'accaccacc', '2[abc]3[cd]ef': 'abcabccdcdcdef', '10[a]': 'a' * 10, 'ab': 'ab'}
        for k, v in cases.items():
            self.assertEqual(N['decode_string'](k), v)
        rc = N['RecentCounter']()
        t, hist = 0, []
        for _ in range(200):
            t += RNG.randint(1, 1500)
            hist.append(t)
            self.assertEqual(rc.ping(t), sum(1 for x in hist if x >= t - 3000))


class A01(unittest.TestCase):
    def test_tree_orders(self):
        N = ns('01_iterative_dfs')
        for _ in range(400):
            root, _ = rand_tree(N['TreeNode'], RNG.randint(0, 12))
            pre, ino, post = rec_orders(root)
            self.assertEqual(N['preorder_traversal'](root), pre)
            self.assertEqual(N['inorder_traversal'](root), ino)
            self.assertEqual(N['postorder_traversal'](root), post)

    def test_nary(self):
        N = ns('01_iterative_dfs')
        for _ in range(300):
            nodes = [N['Node'](i) for i in range(RNG.randint(1, 10))]
            for i in range(1, len(nodes)):
                nodes[RNG.randrange(i)].children.append(nodes[i])
            want = []

            def go(x):
                for c in x.children:
                    go(c)
                want.append(x.val)
            go(nodes[0])
            self.assertEqual(N['postorder_nary'](nodes[0]), want)

    def test_graph_dfs(self):
        f = ns('01_iterative_dfs')['dfs_iterative']
        for _ in range(400):
            n = RNG.randint(1, 8)
            g = [sorted(RNG.sample(range(n), RNG.randint(0, n))) for _ in range(n)]
            seen, want = set(), []

            def go(u):
                seen.add(u)
                want.append(u)
                for v in g[u]:
                    if v not in seen:
                        go(v)
            go(0)
            self.assertEqual(f(g, 0), want, g)

    def test_subtree_sizes(self):
        f = ns('01_iterative_dfs')['subtree_sizes']
        for _ in range(300):
            n = RNG.randint(1, 10)
            par = [-1] + [RNG.randrange(i) for i in range(1, n)]
            edges = [(i, par[i]) if RNG.random() < 0.5 else (par[i], i) for i in range(1, n)]
            want = [1] * n
            for v in range(n - 1, 0, -1):     # 父節點編號比子節點小，倒著累加即可
                want[par[v]] += want[v]
            self.assertEqual(f(n, edges), want)
        self.assertEqual(f(100000, [(i, i + 1) for i in range(99999)])[0], 100000)

    def test_cpp(self):
        out = run_cpp(CH, '01_iterative_dfs', 'inorderTraversal', """
TreeNode* build(int lo, int hi, mt19937& rng) {
    if (lo > hi) return nullptr;
    int mid = lo + rng() % (hi - lo + 1);
    TreeNode* t = new TreeNode(mid); t->left = build(lo, mid - 1, rng); t->right = build(mid + 1, hi, rng); return t;
}
int main() {
    mt19937 rng(9);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 12;
        auto v = inorderTraversal(build(0, n - 1, rng));
        vector<int> want(n); iota(want.begin(), want.end(), 0);
        if (v != want) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A02(unittest.TestCase):
    def test_variants(self):
        N = ns('02_next_greater_element')
        for _ in range(500):
            a = rl(0, 9, 1, 10)
            n = len(a)
            ng = [next((a[j] for j in range(i + 1, n) if a[j] > a[i]), -1) for i in range(n)]
            self.assertEqual(N['next_greater'](a), ng)
            self.assertEqual(N['daily_temperatures'](a), [next((j - i for j in range(i + 1, n) if a[j] > a[i]), 0) for i in range(n)])
            circ = [next((a[(i + d) % n] for d in range(1, n) if a[(i + d) % n] > a[i]), -1) for i in range(n)]
            self.assertEqual(N['next_greater_circular'](a), circ, a)
            u = RNG.sample(range(20), RNG.randint(1, 8))
            sub = RNG.sample(u, RNG.randint(1, len(u)))
            self.assertEqual(N['next_greater_element'](sub, u),
                             [next((u[j] for j in range(u.index(x) + 1, len(u)) if u[j] > x), -1) for x in sub])

    def test_stock_span(self):
        S = ns('02_next_greater_element')['StockSpanner']
        for _ in range(300):
            sp, prices = S(), []
            for _ in range(RNG.randint(1, 12)):
                p = RNG.randint(1, 9)
                prices.append(p)
                want = 0
                for q in reversed(prices):
                    if q > p:
                        break
                    want += 1
                self.assertEqual(sp.next(p), want)

    def test_linked_and_trap(self):
        N = ns('02_next_greater_element')
        for _ in range(400):
            a = rl(1, 9, 1, 9)
            head = None
            for v in reversed(a):
                head = N['ListNode'](v, head)
            self.assertEqual(N['next_larger_nodes'](head), [next((a[j] for j in range(i + 1, len(a)) if a[j] > a[i]), 0) for i in range(len(a))])
            h = rl(0, 6, 0, 10)
            want = sum(max(0, min(max(h[:i + 1]), max(h[i:])) - h[i]) for i in range(len(h)))
            self.assertEqual(N['trap_stack'](h), want, h)

    def test_remove_duplicate_letters(self):
        import itertools
        f = ns('02_next_greater_element')['remove_duplicate_letters']
        for _ in range(300):
            s = ''.join(RNG.choice('abcd') for _ in range(RNG.randint(1, 8)))
            k = len(set(s))
            want = min(''.join(c) for c in itertools.combinations(s, k) if len(set(c)) == k)
            self.assertEqual(f(s), want, s)

    def test_cpp(self):
        out = run_cpp(CH, '02_next_greater_element', 'nextGreater', """
int main() {
    mt19937 rng(10);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 10 + 1; vector<int> a(n); for (auto& x : a) x = rng() % 8;
        auto r = nextGreater(a);
        for (int i = 0; i < n; i++) { int w = -1; for (int j = i + 1; j < n; j++) if (a[j] > a[i]) { w = a[j]; break; } if (r[i] != w) { puts("FAIL"); return 1; } }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A03(unittest.TestCase):
    def brute_rect(self, h):
        return max([min(h[i:j]) * (j - i) for i in range(len(h)) for j in range(i + 1, len(h) + 1)], default=0)

    def test_histogram_and_matrix(self):
        N = ns('03_rectangle_area')
        for _ in range(400):
            h = rl(0, 6, 1, 9)
            orig = h[:]
            self.assertEqual(N['largest_rectangle_area'](h), self.brute_rect(h))
            self.assertEqual(h, orig, '不應修改輸入')
            R, C = RNG.randint(1, 4), RNG.randint(1, 4)
            m = [[RNG.choice('011') for _ in range(C)] for _ in range(R)]
            best = sq = 0
            for r1 in range(R):
                for r2 in range(r1, R):
                    for c1 in range(C):
                        for c2 in range(c1, C):
                            if all(m[r][c] == '1' for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)):
                                best = max(best, (r2 - r1 + 1) * (c2 - c1 + 1))
                                if r2 - r1 == c2 - c1:
                                    sq = max(sq, (r2 - r1 + 1) ** 2)
            self.assertEqual(N['maximal_rectangle'](m), best, m)
            self.assertEqual(N['maximal_square'](m), sq, m)

    def test_sum_mins(self):
        f = ns('03_rectangle_area')['sum_subarray_mins']
        for _ in range(400):
            a = rl(1, 6, 1, 10)
            self.assertEqual(f(a), sum(min(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1)) % (10**9 + 7), a)

    def test_cpp(self):
        out = run_cpp(CH, '03_rectangle_area', 'largestRectangleArea', """
int main() {
    mt19937 rng(11);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 9 + 1; vector<int> h(n); for (auto& x : h) x = rng() % 7;
        int w = 0; for (int i = 0; i < n; i++) { int m = INT_MAX; for (int j = i; j < n; j++) { m = min(m, h[j]); w = max(w, m * (j - i + 1)); } }
        if (largestRectangleArea(h) != w) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class RefLRU:
    def __init__(self, cap):
        self.cap, self.order, self.data = cap, [], {}

    def get(self, k):
        if k not in self.data:
            return -1
        self.order.remove(k)
        self.order.append(k)
        return self.data[k]

    def put(self, k, v):
        if k in self.data:
            self.order.remove(k)
        elif len(self.data) == self.cap:
            del self.data[self.order.pop(0)]
        self.data[k] = v
        self.order.append(k)


class RefLFU:
    def __init__(self, cap):
        self.cap, self.data, self.freq, self.last, self.t = cap, {}, {}, {}, 0

    def _use(self, k):
        self.t += 1
        self.freq[k] = self.freq.get(k, 0) + 1
        self.last[k] = self.t

    def get(self, k):
        if k not in self.data:
            return -1
        self._use(k)
        return self.data[k]

    def put(self, k, v):
        if self.cap == 0:
            return
        if k not in self.data and len(self.data) == self.cap:
            victim = min(self.data, key=lambda x: (self.freq[x], self.last[x]))
            del self.data[victim], self.freq[victim], self.last[victim]
        self.data[k] = v
        self._use(k)


class A04(unittest.TestCase):
    def run_ops(self, impl, ref, cap):
        a, b = impl(cap), ref(cap)
        for _ in range(60):
            k = RNG.randint(0, 5)
            if RNG.random() < 0.5:
                self.assertEqual(a.get(k), b.get(k))
            else:
                v = RNG.randint(0, 99)
                a.put(k, v)
                b.put(k, v)

    def test_lru(self):
        N = ns('04_lru_lfu_design')
        for _ in range(300):
            cap = RNG.randint(1, 4)
            self.run_ops(N['LRUCache'], RefLRU, cap)
            self.run_ops(N['LRUCacheOrdered'], RefLRU, cap)

    def test_lfu(self):
        N = ns('04_lru_lfu_design')
        for _ in range(400):
            self.run_ops(N['LFUCache'], RefLFU, RNG.randint(0, 4))

    def test_cpp(self):
        out = run_cpp(CH, '04_lru_lfu_design', 'class LRUCache', """
int main() {
    mt19937 rng(12);
    for (int it = 0; it < 300; it++) {
        int cap = rng() % 4 + 1; LRUCache c(cap); vector<int> order; map<int,int> data;
        for (int s = 0; s < 60; s++) {
            int k = rng() % 6;
            if (rng() % 2) {
                int want = -1;
                if (data.count(k)) { want = data[k]; order.erase(find(order.begin(), order.end(), k)); order.push_back(k); }
                if (c.get(k) != want) { puts("FAIL"); return 1; }
            } else {
                int v = rng() % 100;
                if (data.count(k)) order.erase(find(order.begin(), order.end(), k));
                else if ((int)data.size() == cap) { data.erase(order.front()); order.erase(order.begin()); }
                data[k] = v; order.push_back(k); c.put(k, v);
            }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A05(unittest.TestCase):
    def test_min_max_stack(self):
        N = ns('05_design_problems')
        for _ in range(300):
            ms, mx, ref = N['MinStack'](), N['MaxStack'](), []
            ref2 = []
            for _ in range(40):
                op = RNG.random()
                if op < 0.45 or not ref:
                    x = RNG.randint(-5, 5)
                    ms.push(x)
                    ref.append(x)
                else:
                    ms.pop()
                    ref.pop()
                if ref:
                    self.assertEqual(ms.top(), ref[-1])
                    self.assertEqual(ms.get_min(), min(ref))
                op = RNG.random()
                if op < 0.45 or not ref2:
                    x = RNG.randint(-5, 5)
                    mx.push(x)
                    ref2.append(x)
                elif op < 0.65:
                    self.assertEqual(mx.pop(), ref2.pop())
                elif op < 0.85:
                    m = max(ref2)
                    i = len(ref2) - 1 - ref2[::-1].index(m)
                    self.assertEqual(mx.pop_max(), m)
                    del ref2[i]
                if ref2:
                    self.assertEqual(mx.top(), ref2[-1])
                    self.assertEqual(mx.peek_max(), max(ref2))

    def test_queue_stack(self):
        from collections import deque
        N = ns('05_design_problems')
        for _ in range(300):
            q, s, rq, rs = N['MyQueue'](), N['MyStack'](), deque(), []
            for _ in range(40):
                if RNG.random() < 0.5 or not rq:
                    x = RNG.randint(0, 9)
                    q.push(x)
                    rq.append(x)
                    s.push(x)
                    rs.append(x)
                else:
                    self.assertEqual(q.peek(), rq[0])
                    self.assertEqual(q.pop(), rq.popleft())
                    self.assertEqual(s.top(), rs[-1])
                    self.assertEqual(s.pop(), rs.pop())
                self.assertEqual(q.empty(), not rq)
                self.assertEqual(s.empty(), not rs)

    def test_iterators(self):
        N = ns('05_design_problems')
        for _ in range(300):
            root, vals = rand_tree(N['TreeNode'], RNG.randint(0, 10), bst=True)
            it, out = N['BSTIterator'](root), []
            while it.has_next():
                out.append(it.next())
            self.assertEqual(out, vals)

            def gen(d):
                return [RNG.randint(0, 9) if d == 0 or RNG.random() < 0.5 else gen(d - 1) for _ in range(RNG.randint(0, 3))]
            nested = gen(3)

            def flat(x):
                return [y for e in x for y in (flat(e) if isinstance(e, list) else [e])]
            it2, out2 = N['NestedIterator'](nested), []
            while it2.has_next():
                out2.append(it2.next())
            self.assertEqual(out2, flat(nested), nested)

    def test_exclusive_time(self):
        f = ns('05_design_problems')['exclusive_time']
        for _ in range(300):
            # 隨機產生合法的呼叫序列，同時逐單位模擬誰在跑
            n = RNG.randint(1, 3)
            logs, stack, t, owner = [], [], 0, []
            for _ in range(RNG.randint(1, 6)):
                fid = RNG.randrange(n)
                logs.append(f'{fid}:start:{t}')
                stack.append(fid)
                while stack:
                    if RNG.random() < 0.4 and len(stack) < 4:
                        break
                    owner.extend([stack[-1]] * RNG.randint(1, 3))
                    t = len(owner)
                    logs.append(f'{stack.pop()}:end:{t - 1}')
                if stack:
                    owner.extend([stack[-1]] * RNG.randint(0, 2))
                    t = len(owner)
                else:
                    t = len(owner)
            while stack:
                owner.append(stack[-1])
                t = len(owner)
                logs.append(f'{stack.pop()}:end:{t - 1}')
            want = [owner.count(i) for i in range(n)]
            self.assertEqual(f(n, logs), want, logs)

    def test_cpp(self):
        out = run_cpp(CH, '05_design_problems', 'class MinStack', """
int main() {
    mt19937 rng(13);
    for (int it = 0; it < 300; it++) {
        MinStack m; vector<int> r;
        for (int s = 0; s < 40; s++) {
            if (r.empty() || rng() % 2) { int x = (int)(rng() % 11) - 5; m.push(x); r.push_back(x); }
            else { m.pop(); r.pop_back(); }
            if (!r.empty() && (m.top() != r.back() || m.getMin() != *min_element(r.begin(), r.end()))) { puts("FAIL"); return 1; }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


if __name__ == '__main__':
    unittest.main(verbosity=1)
