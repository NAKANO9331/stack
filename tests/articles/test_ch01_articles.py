"""第 1 章（資料結構入門）文章程式碼的驗證：python3 tests/articles/test_ch01_articles.py"""
import heapq
import itertools
import math
import os
import sys
import unittest
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '01'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(101)


def ns(name):
    return _ns(CH, name)


def rl(lo=-5, hi=9, nmin=1, nmax=9):
    return [RNG.randint(lo, hi) for _ in range(RNG.randint(nmin, nmax))]


class A00_01(unittest.TestCase):
    def test_pairs(self):
        N = ns('00_introduction')
        for _ in range(300):
            a = rl()
            t = RNG.randint(-5, 15)
            want = any(a[i] + a[j] == t for i in range(len(a)) for j in range(i + 1, len(a)))
            self.assertEqual(N['has_pair_brute'](a, t), want)
            self.assertEqual(N['has_pair_hash'](a, t), want)

    def test_complexity_examples(self):
        N = ns('01_complexity')
        for _ in range(300):
            a = rl(0, 5, 0, 9)
            self.assertEqual(N['sum_all'](a), sum(a))
            self.assertEqual(N['count_equal_pairs'](a), sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] == a[j]))
            self.assertEqual(N['has_duplicate_slow'](a), len(set(a)) < len(a))
            self.assertEqual(N['has_duplicate'](a), len(set(a)) < len(a))
        for n in range(1, 200):
            self.assertEqual(N['count_halvings'](n), n.bit_length() - 1)


class A02(unittest.TestCase):
    def test_list_helpers_and_hashset(self):
        N = ns('02_data_structures')
        for _ in range(200):
            a = rl(0, 9, 0, 8)
            head = N['from_list'](a)
            self.assertEqual(N['to_list'](head), a)
            if a:
                i = RNG.randrange(len(a))
                self.assertEqual(N['get'](head, i), a[i])
        hs, ref = N['MyHashSet'](), set()
        for _ in range(500):
            k = RNG.randint(0, 50)
            op = RNG.random()
            if op < 0.4:
                hs.add(k)
                ref.add(k)
            elif op < 0.7:
                hs.remove(k)
                ref.discard(k)
            else:
                self.assertEqual(hs.contains(k), k in ref)


class A03(unittest.TestCase):
    def test_dynamic_array(self):
        D = ns('03_dynamic_array')['DynamicArray']
        for _ in range(200):
            d, ref = D(), []
            for _ in range(60):
                if RNG.random() < 0.6 or not ref:
                    x = RNG.randint(0, 99)
                    d.append(x)
                    ref.append(x)
                else:
                    self.assertEqual(d.pop(), ref.pop())
                self.assertEqual(len(d), len(ref))
                self.assertGreaterEqual(d.capacity(), len(ref))
                if ref:
                    self.assertLessEqual(d.capacity(), max(1, 4 * len(ref)))
                    i = RNG.randrange(len(ref))
                    self.assertEqual(d[i], ref[i])
                    d[i] = ref[i] = RNG.randint(0, 99)
            with self.assertRaises(IndexError):
                d[len(ref)]
            with self.assertRaises(IndexError):
                d[-1]

    def test_concat(self):
        f = ns('03_dynamic_array')['get_concatenation']
        for _ in range(100):
            a = rl()
            self.assertEqual(f(a), a + a)

    def test_cpp(self):
        out = run_cpp(CH, '03_dynamic_array', 'class DynamicArray', """
int main() {
    DynamicArray<int> d; vector<int> r; mt19937 rng(31);
    for (int s = 0; s < 2000; s++) {
        if (r.empty() || rng() % 3) { int x = rng() % 100; d.push_back(x); r.push_back(x); }
        else { d.pop_back(); r.pop_back(); }
        if (d.size() != r.size() || d.capacity() < r.size()) { puts("FAIL"); return 1; }
        for (size_t i = 0; i < r.size(); i++) if (d.at(i) != r[i]) { puts("FAIL2"); return 1; }
    }
    bool threw = false; try { d.at(d.size()); } catch (const out_of_range&) { threw = true; }
    puts(threw ? "OK" : "FAIL3");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A04(unittest.TestCase):
    def test_hashmap(self):
        N = ns('04_hashmap')
        for _ in range(100):
            hm, ref = N['HashMap'](capacity=2), {}
            ps, ref2 = N['LinearProbingSet'](capacity=2), set()
            for _ in range(200):
                k = RNG.choice([RNG.randint(0, 30), str(RNG.randint(0, 30))])
                op = RNG.random()
                if op < 0.45:
                    v = RNG.randint(0, 9)
                    hm.put(k, v)
                    ref[k] = v
                    ps.add(k)
                    ref2.add(k)
                elif op < 0.7:
                    self.assertEqual(hm.remove(k), k in ref)
                    ref.pop(k, None)
                    ps.remove(k)
                    ref2.discard(k)
                else:
                    self.assertEqual(hm.get(k), ref.get(k))
                    self.assertEqual(ps.contains(k), k in ref2)
                self.assertEqual(len(hm), len(ref))
                self.assertLessEqual(len(hm), 0.75 * hm.bucket_count())

    def test_group_anagrams(self):
        f = ns('04_hashmap')['group_anagrams']
        for _ in range(200):
            words = [''.join(RNG.choice('abc') for _ in range(RNG.randint(0, 3))) for _ in range(RNG.randint(1, 8))]
            got = f(words)
            self.assertEqual(sorted(w for g in got for w in g), sorted(words))
            for g in got:
                self.assertEqual(len({''.join(sorted(w)) for w in g}), 1)
            self.assertEqual(len(got), len({''.join(sorted(w)) for w in words}))


class A05(unittest.TestCase):
    def test_ops(self):
        N = ns('05_linked_list_operations')
        build, to_list = N['build'], N['to_list']
        for _ in range(300):
            a = rl(0, 4, 0, 8)
            v = RNG.randint(0, 4)
            self.assertEqual(to_list(N['remove_elements'](build(a), v)), [x for x in a if x != v])
            self.assertEqual(to_list(N['reverse_list'](build(a))), a[::-1])
            if a:
                l = RNG.randint(1, len(a))
                r = RNG.randint(l, len(a))
                self.assertEqual(to_list(N['reverse_between'](build(a), l, r)), a[:l - 1] + a[l - 1:r][::-1] + a[r:])
                head = build(a)
                node = head
                for _ in range(RNG.randrange(len(a))):
                    node = node.next
                x = RNG.randint(10, 20)
                N['insert_after'](node, x)
                got = to_list(head)
                self.assertEqual(len(got), len(a) + 1)
            b, c = sorted(rl(0, 9, 0, 5)), sorted(rl(0, 9, 0, 5))
            self.assertEqual(to_list(N['merge_two_lists'](build(b), build(c))), sorted(b + c))

    def test_deque(self):
        D = ns('05_linked_list_operations')['MyCircularDeque']
        for _ in range(200):
            k = RNG.randint(1, 5)
            d, ref = D(k), deque()
            for _ in range(40):
                op = RNG.randrange(6)
                x = RNG.randint(0, 9)
                if op == 0:
                    self.assertEqual(d.insert_front(x), len(ref) < k)
                    if len(ref) < k:
                        ref.appendleft(x)
                elif op == 1:
                    self.assertEqual(d.insert_last(x), len(ref) < k)
                    if len(ref) < k:
                        ref.append(x)
                elif op == 2:
                    self.assertEqual(d.delete_front(), bool(ref))
                    if ref:
                        ref.popleft()
                elif op == 3:
                    self.assertEqual(d.delete_last(), bool(ref))
                    if ref:
                        ref.pop()
                self.assertEqual(d.get_front(), ref[0] if ref else -1)
                self.assertEqual(d.get_rear(), ref[-1] if ref else -1)
                self.assertEqual(d.is_full(), len(ref) == k)

    def test_cpp(self):
        out = run_cpp(CH, '05_linked_list_operations', 'reverseList', """
int main() {
    ListNode* h = nullptr; for (int i = 5; i >= 1; i--) h = new ListNode(i, h);
    h = reverseList(h); vector<int> v; while (h) { v.push_back(h->val); h = h->next; }
    puts(v == vector<int>{5, 4, 3, 2, 1} && reverseList(nullptr) == nullptr ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A06(unittest.TestCase):
    def test_structures(self):
        N = ns('06_stack_and_queue')
        for _ in range(200):
            st, q, ref_s, ref_q = N['ArrayStack'](), N['LinkedQueue'](), [], deque()
            for _ in range(40):
                if RNG.random() < 0.55 or not ref_s:
                    x = RNG.randint(0, 9)
                    st.push(x)
                    ref_s.append(x)
                    q.push(x)
                    ref_q.append(x)
                else:
                    self.assertEqual(st.top(), ref_s[-1])
                    self.assertEqual(st.pop(), ref_s.pop())
                    self.assertEqual(q.pop(), ref_q.popleft())
                self.assertEqual(len(st), len(ref_s))
                self.assertEqual(len(q), len(ref_q))
            with self.assertRaises(IndexError):
                N['ArrayStack']().pop()

    def test_circular_queue(self):
        Q = ns('06_stack_and_queue')['MyCircularQueue']
        for _ in range(200):
            k = RNG.randint(1, 5)
            q, ref = Q(k), deque()
            for _ in range(50):
                if RNG.random() < 0.5:
                    x = RNG.randint(0, 9)
                    self.assertEqual(q.en_queue(x), len(ref) < k)
                    if len(ref) < k:
                        ref.append(x)
                else:
                    self.assertEqual(q.de_queue(), bool(ref))
                    if ref:
                        ref.popleft()
                self.assertEqual(q.front(), ref[0] if ref else -1)
                self.assertEqual(q.rear(), ref[-1] if ref else -1)

    def test_cpp(self):
        out = run_cpp(CH, '06_stack_and_queue', 'class MyCircularQueue', """
int main() {
    mt19937 rng(32);
    for (int it = 0; it < 200; it++) {
        int k = rng() % 5 + 1; MyCircularQueue q(k); deque<int> r;
        for (int s = 0; s < 50; s++) {
            if (rng() % 2) { int x = rng() % 10; if (q.enQueue(x) != ((int)r.size() < k)) { puts("FAIL"); return 1; } if ((int)r.size() < k) r.push_back(x); }
            else { if (q.deQueue() != !r.empty()) { puts("FAIL"); return 1; } if (!r.empty()) r.pop_front(); }
            if (q.Front() != (r.empty() ? -1 : r.front()) || q.Rear() != (r.empty() ? -1 : r.back())) { puts("FAIL2"); return 1; }
        }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A07(unittest.TestCase):
    def test_heapify_and_sort(self):
        N = ns('07_heap')
        for _ in range(300):
            a = rl(-9, 9, 0, 12)
            b = a[:]
            N['heapify'](b)
            self.assertTrue(all(b[(i - 1) // 2] <= b[i] for i in range(1, len(b))))
            self.assertEqual(sorted(b), sorted(a))
            self.assertEqual(N['heap_sort'](a), sorted(a))
            h, ref = N['Heap'](lambda x, y: x > y), []
            for x in a:
                h.push(x)
                heapq.heappush(ref, -x)
            while ref:
                self.assertEqual(h.peek(), -ref[0])
                self.assertEqual(h.pop(), -heapq.heappop(ref))
            self.assertEqual(len(h), 0)

    def test_cpp(self):
        out = run_cpp(CH, '07_heap', 'void heapSort', """
int main() {
    mt19937 rng(33);
    for (int it = 0; it < 500; it++) {
        int n = rng() % 12; vector<int> a(n); for (auto& x : a) x = (int)(rng() % 21) - 10;
        auto b = a; heapSort(a); sort(b.begin(), b.end()); if (a != b) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A08(unittest.TestCase):
    def rand_bst(self, T, n):
        vals = RNG.sample(range(50), n)
        root = None
        f = ns('08_tree')['insert_bst']
        for v in vals:
            root = f(root, v)
        return root, vals

    def test_traversals(self):
        N = ns('08_tree')
        for _ in range(200):
            n = RNG.randint(0, 10)
            values = [RNG.randint(0, 9) for _ in range(n)]
            # 隨機把一些位置設成 None（但根不設）
            lv = [v if (i == 0 or RNG.random() < 0.8) else None for i, v in enumerate(values)]
            root = N['build_tree'](lv)
            # 參考：用索引式的層序還原（逐層模擬）
            pre = N['preorder'](root)
            self.assertEqual(sorted(pre), sorted(N['inorder'](root)))
            self.assertEqual(sorted(pre), sorted(N['postorder'](root)))
            flat = [v for level in N['level_order'](root) for v in level]
            self.assertEqual(flat, [v for v in self.level_values(lv)])

    def level_values(self, lv):
        # 依照 LeetCode 格式，層序就是 lv 中「屬於樹的」非 None 值的順序
        if not lv or lv[0] is None:
            return []
        out, queue, i = [lv[0]], [lv[0]], 1
        alive = 1
        while alive and i < len(lv):
            nxt = 0
            for _ in range(alive):
                for _ in range(2):
                    if i < len(lv) and lv[i] is not None:
                        out.append(lv[i])
                        nxt += 1
                    i += 1
            alive = nxt
        return out

    def test_depth_balance(self):
        N = ns('08_tree')
        for _ in range(300):
            root, vals = self.rand_bst(N['TreeNode'], RNG.randint(0, 10))

            def h(x):
                return 0 if not x else 1 + max(h(x.left), h(x.right))

            def bal(x):
                return not x or (abs(h(x.left) - h(x.right)) <= 1 and bal(x.left) and bal(x.right))
            self.assertEqual(N['max_depth'](root), h(root))
            self.assertEqual(N['is_balanced'](root), bal(root))

    def test_bst_ops(self):
        N = ns('08_tree')
        for _ in range(300):
            root, vals = self.rand_bst(N['TreeNode'], RNG.randint(0, 10))
            self.assertEqual(N['inorder'](root), sorted(vals))
            self.assertTrue(N['is_valid_bst'](root))
            for q in range(50):
                node = N['search_bst'](root, q)
                self.assertEqual(node is not None, q in vals)
            if vals:
                k = RNG.choice(vals + [99])
                root = N['delete_node'](root, k)
                rest = sorted(v for v in vals if v != k)
                self.assertEqual(N['inorder'](root), rest)
                self.assertTrue(N['is_valid_bst'](root))
        T = N['TreeNode']
        bad = T(5, T(1), T(6, T(3), T(7)))               # 3 在 5 的右子樹裡，不合法
        self.assertFalse(N['is_valid_bst'](bad))

    def test_cpp(self):
        out = run_cpp(CH, '08_tree', ('struct TreeNode', 'validBST', 'isValidBST'), """
int main() {
    TreeNode* a = new TreeNode(5); a->left = new TreeNode(1); a->right = new TreeNode(6);
    a->right->left = new TreeNode(3); a->right->right = new TreeNode(7);
    TreeNode* b = new TreeNode(2); b->left = new TreeNode(1); b->right = new TreeNode(3);
    TreeNode* c = new TreeNode(INT_MAX);
    puts(!isValidBST(a) && isValidBST(b) && isValidBST(c) ? "OK" : "FAIL");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A09(unittest.TestCase):
    def test_graph(self):
        N = ns('09_graph')
        for _ in range(300):
            n = RNG.randint(1, 7)
            edges = [tuple(RNG.sample(range(n), 2)) for _ in range(RNG.randint(0, 8))] if n > 1 else []
            m = N['to_matrix'](n, edges)
            g = N['to_adjacency_list'](n, edges)
            for u in range(n):
                self.assertEqual(sorted(set(g[u])), [v for v in range(n) if m[u][v]])
            deg = N['degrees'](n, edges)
            self.assertEqual(deg, [len(g[u]) for u in range(n)])
            indeg, outdeg = N['degrees'](n, edges, directed=True)
            self.assertEqual(sum(indeg), len(edges))
            self.assertEqual(outdeg, [sum(1 for a, _ in edges if a == u) for u in range(n)])
            # 可達性參考：反覆擴張
            reach = {0}
            changed = True
            while changed:
                changed = False
                for a, b in edges:
                    for x, y in ((a, b), (b, a)):
                        if x in reach and y not in reach:
                            reach.add(y)
                            changed = True
            self.assertEqual(set(N['bfs_order'](g, 0)), reach)
            self.assertEqual(set(N['dfs_order'](g, 0)), reach)
            self.assertEqual(N['bfs_order'](g, 0)[0], 0)
            d = RNG.randrange(n)
            self.assertEqual(N['valid_path'](n, [list(e) for e in edges], 0, d), d in reach)

    def test_min_vertices(self):
        f = ns('09_graph')['find_smallest_set_of_vertices']
        for _ in range(200):
            n = RNG.randint(1, 7)
            edges = [tuple(sorted(RNG.sample(range(n), 2))) for _ in range(RNG.randint(0, 8))] if n > 1 else []

            def reach_from(S):
                r = set(S)
                changed = True
                while changed:
                    changed = False
                    for a, b in edges:
                        if a in r and b not in r:
                            r.add(b)
                            changed = True
                return r
            best = next(k for k in range(1, n + 1) if any(len(reach_from(c)) == n for c in itertools.combinations(range(n), k)))
            got = f(n, [list(e) for e in edges])
            self.assertEqual(len(got), best)
            self.assertEqual(len(reach_from(got)), n)


class A10(unittest.TestCase):
    def test_python_demo_and_buckets(self):
        N = ns('10_stl_containers')
        self.assertEqual(N['demo'](), (2, 3, 1, 1, 5))
        f = N['contains_nearby_almost_duplicate']
        for _ in range(500):
            a = rl(-10, 10, 1, 9)
            k, t = RNG.randint(1, 4), RNG.randint(0, 4)
            want = any(abs(i - j) <= k and abs(a[i] - a[j]) <= t for i in range(len(a)) for j in range(i + 1, len(a)))
            self.assertEqual(f(a, k, t), want, (a, k, t))

    def test_cpp(self):
        out = run_cpp(CH, '10_stl_containers', 'containsNearbyAlmostDuplicate', """
int main() {
    mt19937 rng(34);
    for (int it = 0; it < 1000; it++) {
        int n = rng() % 9 + 1, k = rng() % 4 + 1, t = rng() % 5; vector<int> a(n); for (auto& x : a) x = (int)(rng() % 21) - 10;
        bool want = false; for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (j - i <= k && abs(a[i] - a[j]) <= t) want = true;
        if (containsNearbyAlmostDuplicate(a, k, t) != want) { puts("FAIL"); return 1; }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


class A11(unittest.TestCase):
    def test_sparse_table(self):
        S = ns('11_advanced_structures')['SparseTable']
        for _ in range(300):
            a = rl(-9, 9, 1, 15)
            for op in (min, max, math.gcd):
                if op is math.gcd:
                    a = [abs(x) for x in a]
                st = S(a, op)
                for _ in range(10):
                    l, r = sorted((RNG.randrange(len(a)), RNG.randrange(len(a))))
                    want = a[l]
                    for x in a[l + 1:r + 1]:
                        want = op(want, x)
                    self.assertEqual(st.query(l, r), want, (a, l, r))

    def test_robots(self):
        f = ns('11_advanced_structures')['maximum_robots']
        for _ in range(300):
            n = RNG.randint(1, 8)
            ch = [RNG.randint(1, 10) for _ in range(n)]
            rc = [RNG.randint(1, 10) for _ in range(n)]
            b = RNG.randint(1, 80)
            best = max([k for k in range(1, n + 1) for i in range(n - k + 1) if max(ch[i:i + k]) + k * sum(rc[i:i + k]) <= b], default=0)
            self.assertEqual(f(ch, rc, b), best)

    def test_cpp(self):
        out = run_cpp(CH, '11_advanced_structures', 'struct SparseTable', """
int main() {
    mt19937 rng(35);
    for (int it = 0; it < 300; it++) {
        int n = rng() % 15 + 1; vector<int> a(n); for (auto& x : a) x = (int)(rng() % 19) - 9;
        SparseTable st(a);
        for (int q = 0; q < 20; q++) { int l = rng() % n, r = rng() % n; if (l > r) swap(l, r);
            if (st.query(l, r) != *min_element(a.begin() + l, a.begin() + r + 1)) { puts("FAIL"); return 1; } }
    }
    puts("OK");
}
""")
        self.assertEqual(out.strip(), 'OK')


if __name__ == '__main__':
    unittest.main(verbosity=1)
