"""字串基礎範例的正確性測試：對照內建函式與暴力解。

執行：python3 tests/patterns/test_string_basics.py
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



def is_pal(x):
    return x == x[::-1]


def test_kmp():
    rng = random.Random(1)
    t, a, b, c = (load("str-kmp", n) for n in ("template", "lc28", "lc459", "lc214"))
    for _ in range(600):
        s = "".join(rng.choice("ab") for _ in range(rng.randint(0, 10)))
        p = "".join(rng.choice("ab") for _ in range(rng.randint(0, 4)))
        assert t.str_str(s, p) == a.str_str(s, p) == s.find(p)
        u = "".join(rng.choice("ab") for _ in range(rng.randint(1, 8)))
        want = any(len(u) % L == 0 and u[:L] * (len(u) // L) == u for L in range(1, len(u)))
        assert b.repeated_substring_pattern(u) == want
        want = next(r[::-1] + u for r in (u[i:] for i in range(len(u), -1, -1)) if False) if False else None
        for i in range(len(u), 0, -1):
            if is_pal(u[:i]):
                want = u[i:][::-1] + u
                break
        assert c.shortest_palindrome(u) == want


def test_palindrome():
    rng = random.Random(2)
    t, a, b, c = (load("str-palindrome", n) for n in ("template", "lc5", "lc680", "lc1745"))
    for _ in range(500):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(1, 9)))
        subs = [s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)]
        pals = [x for x in subs if is_pal(x)]
        for fn in (t.longest_palindrome, a.longest_palindrome):
            got = fn(s)
            assert got in s and is_pal(got) and len(got) == max(map(len, pals))
        want = any(is_pal(s[:i] + s[i + 1:]) for i in range(len(s))) or is_pal(s)
        assert b.valid_palindrome(s) == want
        want = any(is_pal(s[:i]) and is_pal(s[i:j]) and is_pal(s[j:]) for i in range(1, len(s)) for j in range(i + 1, len(s)))
        assert c.check_partitioning(s) == want


def test_hash():
    rng = random.Random(3)
    t, a, b, c = (load("str-hash", n) for n in ("template", "lc187", "lc1297", "lc1316"))
    from collections import Counter
    for _ in range(500):
        s = "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 25)))
        k = rng.randint(1, 4)
        cnt = Counter(s[i:i + k] for i in range(len(s) - k + 1))
        assert sorted(t.repeated_substrings(s, k)) == sorted(x for x, v in cnt.items() if v > 1)
        cnt10 = Counter(s[i:i + 10] for i in range(len(s) - 9))
        assert sorted(a.find_repeated_dna_sequences(s)) == sorted(x for x, v in cnt10.items() if v > 1)
        u = "".join(rng.choice("abc") for _ in range(rng.randint(1, 9)))
        mn = rng.randint(1, 3)
        mx = rng.randint(mn, 4)
        ml = rng.randint(1, 3)
        best = 0
        cn = Counter()
        for L in range(mn, mx + 1):
            for i in range(len(u) - L + 1):
                sub = u[i:i + L]
                if len(set(sub)) <= ml:
                    cn[sub] += 1
        best = max(cn.values(), default=0)
        assert b.max_freq(u, ml, mn, mx) == best
        want = {u[i:i + 2 * L // 2 * 2][: 0] for i in range(0)}
        echo = set()
        for i in range(len(u)):
            for L in range(1, (len(u) - i) // 2 + 1):
                if u[i:i + L] == u[i + L:i + 2 * L]:
                    echo.add(u[i:i + 2 * L])
        assert c.distinct_echo_substrings(u) == len(echo)


def test_trie():
    rng = random.Random(4)
    t, a, c, d = (load("str-trie", n) for n in ("template", "lc208", "lc648", "lc677"))
    for _ in range(300):
        words = ["".join(rng.choice("abc") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(0, 6))]
        for mod in (t, a):
            T = mod.Trie()
            for w in words:
                T.insert(w)
            for _ in range(10):
                q = "".join(rng.choice("abc") for _ in range(rng.randint(1, 5)))
                assert T.search(q) == (q in words)
                assert T.starts_with(q) == any(w.startswith(q) for w in words)
        sent = " ".join("".join(rng.choice("abc") for _ in range(rng.randint(1, 5))) for _ in range(4))
        roots = words
        want = []
        for w in sent.split():
            cand = [r for r in roots if w.startswith(r)]
            want.append(min(cand, key=len) if cand else w)
        assert c.replace_words(roots, sent) == " ".join(want)
        M = d.MapSum()
        ref = {}
        for _ in range(12):
            k = "".join(rng.choice("ab") for _ in range(rng.randint(1, 3)))
            v = rng.randint(1, 9)
            M.insert(k, v)
            ref[k] = v
            p = "".join(rng.choice("ab") for _ in range(rng.randint(1, 2)))
            assert M.sum(p) == sum(x for kk, x in ref.items() if kk.startswith(p))


if __name__ == "__main__":
    tests = [test_kmp, test_palindrome, test_hash, test_trie]
    for fn in tests:
        fn()
    print(f"{len(tests)} tests passed")
