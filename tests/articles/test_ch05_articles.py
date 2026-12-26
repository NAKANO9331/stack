"""第 5 章（鏈結串列與樹）文章程式碼的驗證：python3 tests/articles/test_ch05_articles.py"""
import itertools
import os
import sys
import unittest
from collections import Counter, deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '05'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(505)


def ns(name):
    return _ns(CH, name)


def rl(lo=-5, hi=9, nmin=1, nmax=9):
    return [RNG.randint(lo, hi) for _ in range(RNG.randint(nmin, nmax))]


def rand_tree(T, n, lo=0, hi=9, bst=False):
    """回傳 (root, nodes)。bst=True 時是隨機插入順序的 BST（值互異）。"""
    if n == 0:
        return None, []
    if bst:
        vals = RNG.sample(range(lo, hi + 1), n)
        root = None
        nodes = []
        for v in vals:
            node = T(v)
            nodes.append(node)
            if root is None:
                root = node
                continue
            cur = root
            while True:
                side = 'left' if v < cur.val else 'right'
                if getattr(cur, side) is None:
                    setattr(cur, side, node)
                    break
                cur = getattr(cur, side)
        return root, nodes
    nodes = [T(RNG.randint(lo, hi)) for _ in range(n)]
    for i in range(1, n):
        while True:
            p = nodes[RNG.randrange(i)]
            side = RNG.choice(('left', 'right'))
            if getattr(p, side) is None:
                setattr(p, side, nodes[i])
                break
    return nodes[0], nodes


def preorder(r):
    return [r.val] + preorder(r.left) + preorder(r.right) if r else []


def inorder(r):
    return inorder(r.left) + [r.val] + inorder(r.right) if r else []


def postorder(r):
    return postorder(r.left) + postorder(r.right) + [r.val] if r else []


def levels(r):
    out, q = [], deque([r] if r else [])
    while q:
        lv = []
        for _ in range(len(q)):
            x = q.popleft()
            lv.append(x.val)
            q.extend(c for c in (x.left, x.right) if c)
        out.append(lv)
    return out


def leaf_paths(r):
    if not r:
        return []
    if not r.left and not r.right:
        return [[r]]
    return [[r] + p for c in (r.left, r.right) for p in leaf_paths(c)]


class A00(unittest.TestCase):
    def test_helpers(self):
        N = ns('00_introduction')
        for _ in range(200):
            root, nodes = rand_tree(N['TreeNode'], RNG.randint(0, 9))
            self.assertEqual(N['count_nodes'](root), len(nodes))
            n = RNG.randint(1, 9)
            par = [-1] + [RNG.randrange(i) for i in range(1, n)]
            r, ch = N['children_from_parent'](par)
            self.assertEqual(r, 0)
            for v in range(n):
                self.assertEqual(sorted(ch[v]), [c for c in range(n) if par[c] == v])
            edges = [(i, par[i]) if RNG.random() < 0.5 else (par[i], i) for i in range(1, n)]
            self.assertEqual(N['rooted_from_edges'](n, edges, 0), par)


class A01(unittest.TestCase):
    def test_dedup_and_add(self):
        N = ns('01_basic_operations')
        b, t = N['build'], N['to_list']
        for _ in range(300):
            a = sorted(rl(0, 4, 0, 9))
            self.assertEqual(t(N['delete_duplicates'](b(a))), sorted(set(a)))
            c = Counter(a)
            self.assertEqual(t(N['delete_all_duplicates'](b(a))), [x for x in a if c[x] == 1])
            x, y = RNG.randint(0, 99999), RNG.randint(0, 99999)
            digits = lambda v: [int(d) for d in str(v)[::-1]]  # noqa: E731
            self.assertEqual(t(N['add_two_numbers'](b(digits(x)), b(digits(y)))), digits(x + y))

    def test_intersection(self):
        N = ns('01_basic_operations')
        L = N['ListNode']
        for _ in range(300):
            common = N['build'](rl(0, 9, 0, 4))
            ha, hb = common, common
            for v in rl(0, 9, 0, 4):
                ha = L(v, ha)
            for v in rl(0, 9, 0, 4):
                hb = L(v, hb)
            self.assertIs(N['get_intersection_node'](ha, hb), common)
            self.assertIsNone(N['get_intersection_node'](N['build']([1, 2]), N['build']([1, 2])))

    def test_palindrome_sort_kgroup(self):
        N = ns('01_basic_operations')
        b, t = N['build'], N['to_list']
        for _ in range(300):
            a = rl(0, 2, 1, 8)
            head = b(a)
            self.assertEqual(N['is_palindrome'](head), a == a[::-1])
            self.assertEqual(t(head), a, '應該還原輸入')
            self.assertEqual(t(N['sort_list'](b(a))), sorted(a))
            k = RNG.randint(1, 4)
            want = []
            for i in range(0, len(a), k):
                chunk = a[i:i + k]
                want += chunk[::-1] if len(chunk) == k else chunk
            self.assertEqual(t(N['reverse_k_group'](b(a), k)), want, (a, k))

    def test_copy_random(self):
        N = ns('01_basic_operations')
        R = N['RandomNode']
        for _ in range(200):
            vals = rl(0, 9, 0, 7)
            nodes = [R(v) for v in vals]
            for x, y in zip(nodes, nodes[1:]):
                x.next = y
            for x in nodes:
                x.random = RNG.choice(nodes + [None])
            head = nodes[0] if nodes else None
            copy = N['copy_random_list'](head)
            cn = []
            while copy:
                cn.append(copy)
                copy = copy.next
            self.assertEqual([c.val for c in cn], vals)
            self.assertTrue(all(c is not o for c in cn for o in nodes))
            for o, c in zip(nodes, cn):
                self.assertEqual(None if o.random is None else nodes.index(o.random), None if c.random is None else cn.index(c.random))

    def test_cpp(self):
        out = run_cpp(CH, '01_basic_operations', 'reverseKGroup', """
int main() {
    mt19937 rng(36);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 9, k = rng() % 4 + 1; vector<int> a(n); for (auto& x : a) x = rng() % 10;
        ListNode* h = nullptr; for (int i = n - 1; i >= 0; i--) h = new ListNode(a[i], h);
        h = reverseKGroup(h, k); vector<int> got; while (h) { got.push_back(h->val); h = h->next; }
        vector<int> want; for (int i = 0; i < n; i += k) { int e = min(n, i + k); if (e - i == k) for (int j = e - 1; j >= i; j--) want.push_back(a[j]); else for (int j = i; j < e; j++) want.push_back(a[j]); }
        if (got != want) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class RefLRU:
    def __init__(self, cap):
        self.cap, self.d = cap, {}

    def get(self, k):
        if k not in self.d:
            return -1
        self.d[k] = self.d.pop(k)
        return self.d[k]

    def put(self, k, v):
        if self.cap == 0:
            return
        self.d.pop(k, None)
        if len(self.d) == self.cap:
            del self.d[next(iter(self.d))]
        self.d[k] = v


class RefLFU:
    def __init__(self, cap):
        self.cap, self.d, self.f, self.t, self.last = cap, {}, {}, 0, {}

    def _use(self, k):
        self.t += 1
        self.f[k] = self.f.get(k, 0) + 1
        self.last[k] = self.t

    def get(self, k):
        if k not in self.d:
            return -1
        self._use(k)
        return self.d[k]

    def put(self, k, v):
        if self.cap == 0:
            return
        if k not in self.d and len(self.d) == self.cap:
            victim = min(self.d, key=lambda x: (self.f[x], self.last[x]))
            for m in (self.d, self.f, self.last):
                del m[victim]
        self.d[k] = v
        self._use(k)


class A02(unittest.TestCase):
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

    def test_lru_lfu(self):
        N = ns('02_lru_lfu_cache')
        for _ in range(300):
            cap = RNG.randint(0, 4)
            self.run_ops(N['LRUCache'], RefLRU, cap)
            self.run_ops(N['LFUCache'], RefLFU, cap)

    def test_ttl(self):
        T = ns('02_lru_lfu_cache')['TTLCache']
        for _ in range(300):
            cap = RNG.randint(1, 3)
            c, data, now = T(cap), {}, 0          # data: key -> [value, expire, last_used]
            for step in range(40):
                now += RNG.randint(0, 2)
                k = RNG.randint(0, 4)
                if RNG.random() < 0.5:
                    if k in data and data[k][1] > now:
                        data[k][2] = step
                        want = data[k][0]
                    else:
                        data.pop(k, None)
                        want = -1
                    self.assertEqual(c.get(k, now), want)
                else:
                    v, ttl = RNG.randint(0, 9), RNG.randint(1, 6)
                    data.pop(k, None)
                    if len(data) >= cap:
                        for kk in [kk for kk, x in data.items() if x[1] <= now]:
                            del data[kk]
                    if len(data) >= cap:
                        del data[min(data, key=lambda kk: data[kk][2])]
                    data[k] = [v, now + ttl, step]
                    c.put(k, v, ttl, now)

    def test_all_one(self):
        A = ns('02_lru_lfu_cache')['AllOne']
        for _ in range(300):
            a, cnt = A(), Counter()
            for _ in range(40):
                k = RNG.choice('abcde')
                if cnt[k] and RNG.random() < 0.4:
                    a.dec(k)
                    cnt[k] -= 1
                    if not cnt[k]:
                        del cnt[k]
                else:
                    a.inc(k)
                    cnt[k] += 1
                if cnt:
                    self.assertEqual(cnt[a.get_max_key()], max(cnt.values()))
                    self.assertEqual(cnt[a.get_min_key()], min(cnt.values()))
                else:
                    self.assertEqual((a.get_max_key(), a.get_min_key()), ('', ''))

    def test_cpp(self):
        out = run_cpp(CH, '02_lru_lfu_cache', 'class LFUCache', """
int main() {
    mt19937 rng(37);
    for (int it = 0; it < 300; it++) {
        int cap = rng() % 4; LFUCache c(cap);
        map<int,int> d, f, last; int t = 0;
        for (int s = 0; s < 60; s++) {
            int k = rng() % 6;
            if (rng() % 2) {
                int want = -1; if (d.count(k)) { want = d[k]; f[k]++; last[k] = ++t; }
                if (c.get(k) != want) { puts("FAIL"); return 1; }
            } else {
                int v = rng() % 100; c.put(k, v); if (cap == 0) continue;
                if (!d.count(k) && (int)d.size() == cap) { int vic = -1; for (auto& [kk, _] : d) if (vic < 0 || make_pair(f[kk], last[kk]) < make_pair(f[vic], last[vic])) vic = kk; d.erase(vic); f.erase(vic); last.erase(vic); }
                d[k] = v; f[k]++; last[k] = ++t;
            }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A03(unittest.TestCase):
    def test_skiplist(self):
        S = ns('03_skip_list')['Skiplist']
        for seed in range(150):
            sl, ref = S(seed), []
            for _ in range(60):
                x = RNG.randint(0, 12)
                op = RNG.random()
                if op < 0.45:
                    sl.add(x)
                    ref.append(x)
                elif op < 0.75:
                    self.assertEqual(sl.erase(x), x in ref)
                    if x in ref:
                        ref.remove(x)
                else:
                    self.assertEqual(sl.search(x), x in ref)
                self.assertEqual(sl.to_list(), sorted(ref))

    def test_cpp(self):
        out = run_cpp(CH, '03_skip_list', 'class Skiplist', """
int main() {
    mt19937 rng(38); Skiplist s; multiset<int> r;
    for (int it = 0; it < 5000; it++) {
        int x = rng() % 30, op = rng() % 3;
        if (op == 0) { s.add(x); r.insert(x); }
        else if (op == 1) { bool want = r.count(x); if (s.erase(x) != want) { puts("FAIL"); return 1; } if (want) r.erase(r.find(x)); }
        else if (s.search(x) != (bool)r.count(x)) { puts("FAIL2"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A04(unittest.TestCase):
    def test_levels(self):
        N = ns('04_binary_tree')
        for _ in range(300):
            root, nodes = rand_tree(N['TreeNode'], RNG.randint(0, 10))
            lv = levels(root)
            self.assertEqual(N['level_order'](root), lv)
            self.assertEqual(N['zigzag_level_order'](root), [l if i % 2 == 0 else l[::-1] for i, l in enumerate(lv)])
            self.assertEqual(N['right_side_view'](root), [l[-1] for l in lv])
            self.assertEqual(N['min_depth'](root), min((len(p) for p in leaf_paths(root)), default=0))

    def test_symmetric(self):
        N = ns('04_binary_tree')
        T = N['TreeNode']

        def mirror(r):
            return T(r.val, mirror(r.right), mirror(r.left)) if r else None

        def same(a, b):
            return (a is None and b is None) or (a is not None and b is not None and a.val == b.val and same(a.left, b.left) and same(a.right, b.right))
        for _ in range(300):
            sub, _ = rand_tree(T, RNG.randint(0, 5), 0, 2)
            if RNG.random() < 0.5:
                root = T(1, sub, mirror(sub))
            else:
                other, _ = rand_tree(T, RNG.randint(0, 5), 0, 2)
                root = T(1, sub, other)
            self.assertEqual(N['is_symmetric'](root), same(root.left, mirror(root.right)))

    def test_build(self):
        N = ns('04_binary_tree')
        for _ in range(300):
            n = RNG.randint(0, 10)
            root, nodes = rand_tree(N['TreeNode'], n)
            for i, x in enumerate(nodes):
                x.val = i * 3 + 1                  # 值互不相同
            pre, ino, post = preorder(root), inorder(root), postorder(root)
            r1 = N['build_tree'](pre, ino)
            self.assertEqual((preorder(r1), inorder(r1)), (pre, ino))
            r2 = N['build_tree_post'](ino, post)
            self.assertEqual((inorder(r2), postorder(r2)), (ino, post))
            s = N['serialize'](root)
            r3 = N['deserialize'](s)
            self.assertEqual((preorder(r3), inorder(r3)), (pre, ino))

    def test_lca(self):
        N = ns('04_binary_tree')
        for _ in range(300):
            root, nodes = rand_tree(N['TreeNode'], RNG.randint(2, 10))
            parent = {}
            for x in nodes:
                for c in (x.left, x.right):
                    if c:
                        parent[c] = x
            p, q = RNG.sample(nodes, 2)

            def anc(x):
                out = [x]
                while x in parent:
                    x = parent[x]
                    out.append(x)
                return out
            want = next(x for x in anc(p) if x in anc(q))
            self.assertIs(N['lowest_common_ancestor'](root, p, q), want)
            broot, bnodes = rand_tree(N['TreeNode'], RNG.randint(2, 10), 0, 40, bst=True)
            bp = {}
            for x in bnodes:
                for c in (x.left, x.right):
                    if c:
                        bp[c] = x
            p, q = RNG.sample(bnodes, 2)

            def banc(x):
                out = [x]
                while x in bp:
                    x = bp[x]
                    out.append(x)
                return out
            self.assertIs(N['lca_bst'](broot, p, q), next(x for x in banc(p) if x in banc(q)))

    def test_cpp(self):
        out = run_cpp(CH, '04_binary_tree', ('struct TreeNode', 'buildRange', 'buildTree'), """
void pre(TreeNode* r, vector<int>& o) { if (!r) return; o.push_back(r->val); pre(r->left, o); pre(r->right, o); }
void in(TreeNode* r, vector<int>& o) { if (!r) return; in(r->left, o); o.push_back(r->val); in(r->right, o); }
int main() {
    vector<int> p = {3, 9, 20, 15, 7}, i = {9, 3, 15, 20, 7}, a, b;
    TreeNode* r = buildTree(p, i); pre(r, a); in(r, b);
    puts(a == p && b == i ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A05(unittest.TestCase):
    def test_nary(self):
        N = ns('05_tree')
        for _ in range(300):
            nodes = [N['Node'](i) for i in range(RNG.randint(1, 10))]
            for i in range(1, len(nodes)):
                nodes[RNG.randrange(i)].children.append(nodes[i])
            want_pre = []

            def go(x, d):
                want_pre.append(x.val)
                return max([d] + [go(c, d + 1) for c in x.children])
            depth = go(nodes[0], 1)
            self.assertEqual(N['preorder_nary'](nodes[0]), want_pre)
            self.assertEqual(N['max_depth_nary'](nodes[0]), depth)
            lv, q = [], [nodes[0]]
            while q:
                lv.append([x.val for x in q])
                q = [c for x in q for c in x.children]
            self.assertEqual(N['level_order_nary'](nodes[0]), lv)
        self.assertEqual(N['max_depth_nary'](None), 0)

    def test_bst_ops(self):
        N = ns('05_tree')
        T = N['TreeNode']
        for _ in range(300):
            root, nodes = rand_tree(T, RNG.randint(1, 10), 0, 40, bst=True)
            vals = sorted(x.val for x in nodes)
            k = RNG.randint(1, len(vals))
            self.assertEqual(N['kth_smallest'](root, k), vals[k - 1])

            def height(r):
                return 0 if not r else 1 + max(height(r.left), height(r.right))

            def balanced(r):
                return not r or (abs(height(r.left) - height(r.right)) <= 1 and balanced(r.left) and balanced(r.right))
            b = N['balance_bst'](root)
            self.assertEqual(inorder(b), vals)
            self.assertTrue(balanced(b))
            c = N['sorted_array_to_bst'](vals)
            self.assertEqual(inorder(c), vals)
            self.assertTrue(balanced(c))
            head = N['tree_to_doubly_list'](root)
            out, x = [], head
            for _ in range(len(vals)):
                out.append(x.val)
                self.assertIs(x.right.left, x)
                x = x.right
            self.assertIs(x, head)
            self.assertEqual(out, vals)

    def test_avl(self):
        N = ns('05_tree')
        for _ in range(200):
            root = None
            vals = [RNG.randint(0, 50) for _ in range(RNG.randint(1, 40))]
            if RNG.random() < 0.3:
                vals.sort()
            for v in vals:
                root = N['avl_insert'](root, v)

            def check(r):
                if not r:
                    return 0
                lh, rh = check(r.left), check(r.right)
                self.assertLessEqual(abs(lh - rh), 1)
                self.assertEqual(r.height, 1 + max(lh, rh))
                return 1 + max(lh, rh)
            check(root)
            self.assertEqual(inorder(root), sorted(vals))

    def test_cpp(self):
        out = run_cpp(CH, '05_tree', ('struct AVL', 'int h(', 'rotateRight'), """
int main() {
    AVL* c = new AVL(3); c->left = new AVL(2); c->left->left = new AVL(1); c->left->height = 2; c->height = 3;
    AVL* r = rotateRight(c);
    puts(r->val == 2 && r->left->val == 1 && r->right->val == 3 && r->height == 2 && r->right->height == 1 ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A06(unittest.TestCase):
    def test_paths(self):
        N = ns('06_tree_backtracking')
        for _ in range(300):
            root, nodes = rand_tree(N['TreeNode'], RNG.randint(0, 10), -3, 5)
            paths = leaf_paths(root)
            self.assertEqual(sorted(N['binary_tree_paths'](root)), sorted('->'.join(str(x.val) for x in p) for p in paths))
            t = RNG.randint(-3, 8)
            self.assertEqual(sorted(N['path_sum'](root, t)), sorted([x.val for x in p] for p in paths if sum(x.val for x in p) == t))
            # 任意向下路徑
            cnt = 0
            for p in paths:
                pass
            downs = 0
            for x in nodes:
                stack = [(x, x.val)]
                while stack:
                    y, s = stack.pop()
                    downs += s == t
                    for c in (y.left, y.right):
                        if c:
                            stack.append((c, s + c.val))
            self.assertEqual(N['path_sum_iii'](root, t), downs)

    def test_numbers_and_pseudo(self):
        N = ns('06_tree_backtracking')
        for _ in range(300):
            root, nodes = rand_tree(N['TreeNode'], RNG.randint(1, 9), 1, 9)
            paths = leaf_paths(root)
            self.assertEqual(N['sum_numbers'](root), sum(int(''.join(str(x.val) for x in p)) for p in paths))
            self.assertEqual(N['pseudo_palindromic_paths'](root),
                             sum(1 for p in paths if sum(v % 2 for v in Counter(x.val for x in p).values()) <= 1))

    def test_cpp(self):
        out = run_cpp(CH, '06_tree_backtracking', ('struct TreeNode', 'pathDfs', 'pathSum'), """
int main() {
    TreeNode* r = new TreeNode(5); r->left = new TreeNode(4); r->right = new TreeNode(8);
    r->left->left = new TreeNode(11); r->left->left->left = new TreeNode(7); r->left->left->right = new TreeNode(2);
    r->right->left = new TreeNode(13); r->right->right = new TreeNode(4); r->right->right->left = new TreeNode(5); r->right->right->right = new TreeNode(1);
    auto out = pathSum(r, 22);
    set<vector<int>> s(out.begin(), out.end());
    puts(s == set<vector<int>>{{5, 4, 11, 2}, {5, 8, 4, 5}} ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


if __name__ == '__main__':
    unittest.main(verbosity=1)
