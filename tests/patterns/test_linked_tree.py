"""鏈結串列與二元樹範例的正確性測試：對照暴力解。

執行：python3 tests/patterns/test_linked_tree.py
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



class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def L(folder, name):
    m = load(folder, name)
    m.ListNode = ListNode
    return m


def mk(vals):
    head = None
    for v in reversed(vals):
        head = ListNode(v, head)
    return head


def to_list(h):
    out = []
    while h:
        out.append(h.val)
        h = h.next
    return out


def rand_tree(rng, depth=4, p=0.75, lo=-9, hi=9):
    if depth == 0 or rng.random() > p:
        return None
    return TreeNode(rng.randint(lo, hi), rand_tree(rng, depth - 1, p, lo, hi), rand_tree(rng, depth - 1, p, lo, hi))


def nodes_of(root):
    out = []
    stack = [root] if root else []
    while stack:
        n = stack.pop()
        out.append(n)
        for c in (n.left, n.right):
            if c:
                stack.append(c)
    return out


def levels(root):
    res = []

    def go(n, d):
        if not n:
            return
        if d == len(res):
            res.append([])
        res[d].append(n.val)
        go(n.left, d + 1)
        go(n.right, d + 1)
    go(root, 0)
    return res


def adjacency(root):
    adj = {id(n): [] for n in nodes_of(root)}
    for n in nodes_of(root):
        for c in (n.left, n.right):
            if c:
                adj[id(n)].append(id(c))
                adj[id(c)].append(id(n))
    return adj


def dist_all(root):
    adj = adjacency(root)
    res = {}
    for s in adj:
        d = {s: 0}
        q = [s]
        for u in q:
            for v in adj[u]:
                if v not in d:
                    d[v] = d[u] + 1
                    q.append(v)
        res[s] = d
    return res


def test_list_pointer():
    rng = random.Random(1)
    t, a, b, c, d = (L("list-pointer", n) for n in ("template", "lc206", "lc21", "lc92", "lc2"))
    for _ in range(400):
        xs = [rng.randint(0, 9) for _ in range(rng.randint(0, 7))]
        assert to_list(t.reverse_list(mk(xs))) == xs[::-1]
        assert to_list(a.reverse_list(mk(xs))) == xs[::-1]
        p = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 5)))
        q = sorted(rng.randint(0, 9) for _ in range(rng.randint(0, 5)))
        assert to_list(b.merge_two_lists(mk(p), mk(q))) == sorted(p + q)
        if xs:
            l = rng.randint(1, len(xs))
            r = rng.randint(l, len(xs))
            want = xs[:l - 1] + xs[l - 1:r][::-1] + xs[r:]
            assert to_list(c.reverse_between(mk(xs), l, r)) == want
        x = [rng.randint(0, 9) for _ in range(rng.randint(1, 5))]
        y = [rng.randint(0, 9) for _ in range(rng.randint(1, 5))]
        num = lambda v: sum(d * 10 ** i for i, d in enumerate(v))
        got = to_list(d.add_two_numbers(mk(x), mk(y)))
        assert num(got) == num(x) + num(y)
        assert all(0 <= v <= 9 for v in got)


def test_tree_dfs():
    rng = random.Random(2)
    t, a, b, c, d = (load("tree-dfs", n) for n in ("template", "lc104", "lc543", "lc236", "lc112"))
    for _ in range(500):
        root = rand_tree(rng)
        ns = nodes_of(root)
        depth = max((len(p) for p in [levels(root)]), default=0) if root else 0
        assert t.max_depth(root) == a.max_depth(root) == depth
        dist = dist_all(root)
        want = max((max(dd.values()) for dd in dist.values()), default=0)
        assert b.diameter_of_binary_tree(root) == want
        if ns:
            p, q = rng.choice(ns), rng.choice(ns)
            got = c.lowest_common_ancestor(root, p, q)
            # 暴力：找兩者的根到節點路徑，最後一個共同節點
            def path(target):
                out = []

                def go(n):
                    if n is None:
                        return False
                    out.append(n)
                    if n is target or go(n.left) or go(n.right):
                        return True
                    out.pop()
                    return False
                go(root)
                return out
            pp, pq = path(p), path(q)
            common = [x for x, y in zip(pp, pq) if x is y]
            assert got is common[-1]
        # 路徑和：枚舉所有根到葉
        sums = []

        def go(n, acc):
            if n is None:
                return
            acc += n.val
            if not n.left and not n.right:
                sums.append(acc)
            go(n.left, acc)
            go(n.right, acc)
        go(root, 0)
        for target in range(-12, 13):
            assert d.has_path_sum(root, target) == (target in sums)


def test_tree_bfs():
    rng = random.Random(3)
    t, a, b, c, d, e = (load("tree-bfs", n) for n in ("template", "lc102", "lc199", "lc637", "lc111", "lc103"))
    for _ in range(500):
        root = rand_tree(rng)
        lv = levels(root)
        assert t.level_order(root) == a.level_order(root) == lv
        if root:
            assert b.right_side_view(root) == [x[-1] for x in lv]
            assert all(abs(x - y) < 1e-9 for x, y in zip(c.average_of_levels(root), [sum(v) / len(v) for v in lv]))
            leaf_depths = []

            def go(n, dd):
                if n is None:
                    return
                if not n.left and not n.right:
                    leaf_depths.append(dd)
                go(n.left, dd + 1)
                go(n.right, dd + 1)
            go(root, 1)
            assert d.min_depth(root) == min(leaf_depths)
            assert e.zigzag_level_order(root) == [v if i % 2 == 0 else v[::-1] for i, v in enumerate(lv)]
        else:
            assert d.min_depth(root) == 0 and e.zigzag_level_order(root) == []


if __name__ == "__main__":
    tests = [test_list_pointer, test_tree_dfs, test_tree_bfs]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
