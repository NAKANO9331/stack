"""逐步軌跡演示的測試：

1. traces/*.json 與 scripts/generate/gen_traces.py 目前的產生結果一致（沒人手改過、也沒忘了重新產生）
2. 格式正確：指標、格子樣式、第二列都在範圍內；步驟用到的階段都存在
3. 軌跡的最終結果，和 code/<技巧>/ 裡真正的範例程式在同一筆輸入上算出的一樣
4. 模板的每個 `# @標記` 都至少有一個步驟用到（演示時每一行都有機會亮起來）

執行：python3 tests/patterns/test_traces.py
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / "src" / "data" / "patterns" / "code"
TRACES = ROOT / "src" / "data" / "patterns" / "traces"
sys.path.insert(0, str(ROOT / "scripts" / "generate"))
import gen_traces  # noqa: E402


def load(folder, name):
    spec = importlib.util.spec_from_file_location(f"{folder}_{name}", CODE / folder / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def markers(folder):
    return set(re.findall(r"#\s*@([a-z]+)\b", (CODE / folder / "template.py").read_text(encoding="utf8")))


def stored(id):
    return json.loads((TRACES / f"{id}.json").read_text(encoding="utf8"))


def test_files_match_generator():
    for id, gen in gen_traces.GENERATORS.items():
        assert (TRACES / f"{id}.json").read_text(encoding="utf8") == gen_traces.render(gen()), id
    on_disk = {p.stem for p in TRACES.glob("*.json")}
    assert on_disk == set(gen_traces.GENERATORS), f"多出或缺少的軌跡檔：{on_disk ^ set(gen_traces.GENERATORS)}"


def test_format():
    for id in gen_traces.GENERATORS:
        d = stored(id)
        n = len(d["cells"])
        assert d["steps"], id
        row2_len = None
        for k, s in enumerate(d["steps"]):
            where = f"{id} 第 {k + 1} 步"
            assert s["phase"] in d["phases"], f"{where}：階段 {s['phase']} 沒有定義"
            cells = s.get("cells", d["cells"])
            assert len(cells) == n, f"{where}：cells 長度不對"
            for m in s["marks"]:
                assert 0 <= m["at"] < n, f"{where}：指標 {m} 超出範圍"
                assert m.get("pos", "bottom") in ("top", "bottom")
            for i, c in s["cls"].items():
                assert 0 <= int(i) < n, f"{where}：樣式下標 {i} 超出範圍"
                assert c in ("a", "b", "x", "hot"), f"{where}：樣式 {c} 不合法"
            if "row2" in s:
                row2_len = row2_len or len(s["row2"])
                assert len(s["row2"]) == row2_len, f"{where}：第二列長度改變"
                assert d.get("row2Label"), f"{where}：有第二列卻沒有 row2Label"
            for key in ("note", "state", "answer"):
                assert s[key], f"{where}：{key} 不能是空的"
        for tone in (p["tone"] for p in d["phases"].values()):
            assert tone in ("blue", "orange", "green", "red", "dark", "gray")


def test_markers_all_used():
    for id in gen_traces.GENERATORS:
        d = stored(id)
        used = {s["phase"] for s in d["steps"]}
        want = markers(id)
        assert used <= want, f"{id}：步驟用了模板沒有的標記 {used - want}"
        assert want <= used, f"{id}：模板的標記 {want - used} 沒有任何步驟用到"
        assert set(d["phases"]) == want, f"{id}：phases 定義與模板標記不一致"


def test_results_match_real_code():
    r = lambda id: stored(id)["result"]
    assert r("opposite-sum") == load("opposite-sum", "template").two_sum_sorted([1, 2, 4, 7, 11, 15], 15)
    assert r("opposite-shrink") == load("opposite-shrink", "template").max_area([2, 5, 3, 8, 4, 6])
    nums = [0, 0, 1, 1, 1, 2]
    assert r("same-direction") == load("same-direction", "template").remove_duplicates(nums)
    assert r("next-greater") == load("next-greater", "template").next_greater([3, 1, 4, 2, 5])
    assert r("rectangle") == load("rectangle", "template").largest_rectangle([2, 1, 5, 6, 2])
    assert r("lexicographic") == load("lexicographic", "template").remove_k_digits("1432219", 3)
    assert r("monotone-queue") == load("monotone-queue", "template").max_sliding_window([5, 3, 4, 1, 2, 0], 3)
    q = load("prefix-range", "template").PrefixSum([3, -2, 5, 1, 4])
    assert r("prefix-range") == q.query(1, 3)
    assert r("prefix-hash") == load("prefix-hash", "template").subarray_sum([1, 1, 1, 2], 2)
    assert r("difference-array") == load("difference-array", "template").apply_range_adds(5, [(1, 3, 2), (2, 4, 3)])
    assert r("top-k") == load("top-k", "template").kth_largest([3, 2, 1, 5, 6, 4], 2)
    assert r("greedy-heap") == load("greedy-heap", "template").last_stone_weight([2, 7, 4, 1, 8, 1])
    assert r("sweep-heap") == load("sweep-heap", "template").min_meeting_rooms([[0, 30], [5, 10], [15, 20], [20, 25]])
    edges = [(0, 1), (1, 2), (3, 4), (2, 0)]
    assert r("uf-count") == load("uf-count", "template").count_components(6, edges)
    assert r("uf-group") == load("uf-group", "template").smallest_string_with_swaps("dcab", [[0, 3], [1, 2]])
    assert r("dp-linear") == load("dp-linear", "template").rob([2, 7, 9, 3, 1])
    assert r("knapsack") == load("knapsack", "template").can_partition([1, 5, 11, 5])
    assert r("seq-dp") == load("seq-dp", "template").lcs("abcde", "ace")
    assert r("sort-match") == load("sort-match", "template").find_content_children([7, 1, 10, 2], [9, 1, 5, 3])
    assert r("greedy-interval") == load("greedy-interval", "template").erase_overlap_intervals([[1, 2], [2, 3], [3, 4], [1, 3]])
    assert r("greedy-reach") == load("greedy-reach", "template").can_jump([3, 2, 1, 0, 4])
    assert r("bt-subset") == load("bt-subset", "template").subsets([1, 2, 3])
    assert r("bt-permutation") == load("bt-permutation", "template").permutations([1, 2, 3])
    assert r("bt-constraint") == load("bt-constraint", "template").total_n_queens(4)
    assert r("grid-dfs") == load("grid-dfs", "template").num_islands([["1", "1", "0", "0"], ["0", "1", "0", "1"], ["0", "0", "0", "1"]])
    assert r("bfs-shortest") == load("bfs-shortest", "template").shortest_path_binary_matrix([[0, 0, 0], [1, 1, 0], [1, 1, 0]])
    assert r("topo-sort") == load("topo-sort", "template").find_order(6, [[1, 0], [2, 0], [3, 1], [3, 2], [4, 3]])
    assert r("dijkstra") == [None if x == float("inf") else x for x in load("dijkstra", "template").dijkstra(5, [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5), (3, 4, 3)], 0)]
    assert r("bellman-ford") == load("bellman-ford", "template").find_cheapest_price(4, [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]], 0, 3, 1)
    assert r("floyd") == [[None if x == float("inf") else x for x in row] for row in load("floyd", "template").floyd(4, [(0, 1, 3), (1, 2, 1), (2, 3, 2), (0, 3, 10)])]
    assert r("bit-basic") == load("bit-basic", "template").hamming_weight(44)
    assert r("bit-xor") == load("bit-xor", "template").single_number([4, 1, 2, 1, 2])
    assert r("math-gcd") == load("math-gcd", "template").gcd(252, 105)
    assert r("math-sieve") == load("math-sieve", "template").count_primes(30)
    assert r("str-kmp") == load("str-kmp", "template").str_str("abcabcabd", "abcabd")
    assert r("str-palindrome") == load("str-palindrome", "template").longest_palindrome("babad")
    assert r("str-hash") == load("str-hash", "template").repeated_substrings("abcabcab", 3)
    _T = load("str-trie", "template").Trie()
    for _w in ("app", "apt", "apple"): _T.insert(_w)
    assert r("str-trie") == _T.search("apple")
    import types
    _h = None
    for _v in (5, 4, 3, 2, 1): _h = types.SimpleNamespace(val=_v, next=_h)
    _t = load("list-pointer", "template").reverse_list(_h)
    _o = []
    while _t: _o.append(_t.val); _t = _t.next
    assert r("list-pointer") == _o
    _N = lambda v, l=None, rr=None: types.SimpleNamespace(val=v, left=l, right=rr)
    _tree = _N(3, _N(9), _N(20, _N(15), _N(7)))
    assert r("tree-dfs") == load("tree-dfs", "template").max_depth(_tree)
    assert r("tree-bfs") == load("tree-bfs", "template").level_order(_tree)
    assert r("uf-size") == load("uf-size", "template").largest_component(7, [(0, 1), (2, 3), (1, 3), (4, 5), (5, 6), (4, 6)])


def test_every_trace_is_registered_in_ts_index():
    index = (TRACES / "index.ts").read_text(encoding="utf8")
    for id in gen_traces.GENERATORS:
        assert f"./{id}.json" in index, f"traces/index.ts 沒有登記 {id}"


if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for name, fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
