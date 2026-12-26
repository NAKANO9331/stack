"""第 14 章（字串）文章程式碼的驗證：python3 tests/articles/test_ch14_articles.py"""
import itertools
import os
import re
import sys
import unittest
from collections import Counter
from functools import lru_cache

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from article_harness import make_common_tests, ns as _ns, rng, run_cpp  # noqa: E402

CH = '14'
CppCompiles, Format = make_common_tests(CH)
RNG = rng(1414)


def ns(name):
    return _ns(CH, name)


def rs(alpha, lo, hi):
    return ''.join(RNG.choice(alpha) for _ in range(RNG.randint(lo, hi)))


def occurrences(t, p):
    return [i for i in range(len(t) - len(p) + 1) if t[i:i + len(p)] == p]


def is_pal(x):
    return x == x[::-1]


def longest_pal_len(s):
    return max((j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1) if is_pal(s[i:j])), default=0)


def lcs(a, b):
    @lru_cache(None)
    def f(i, j):
        if i == len(a) or j == len(b):
            return 0
        return f(i + 1, j + 1) + 1 if a[i] == b[j] else max(f(i + 1, j), f(i, j + 1))
    return f(0, 0)


def edit(a, b):
    @lru_cache(None)
    def f(i, j):
        if i == len(a) or j == len(b):
            return len(a) - i + len(b) - j
        if a[i] == b[j]:
            return f(i + 1, j + 1)
        return 1 + min(f(i + 1, j + 1), f(i + 1, j), f(i, j + 1))
    return f(0, 0)


class A00(unittest.TestCase):
    def test_all(self):
        N = ns('00_introduction')
        self.assertEqual(N['build_slow'](23), N['build_fast'](23))
        for _ in range(300):
            s, t = rs('abc', 0, 6), rs('abc', 0, 6)
            self.assertEqual(N['is_anagram'](s, t), sorted(s) == sorted(t))
            c = Counter(s)
            self.assertEqual(N['first_uniq_char'](s), next((i for i, ch in enumerate(s) if c[ch] == 1), -1))
            arr = list(s)
            N['reverse_string'](arr)
            self.assertEqual(arr, list(s[::-1]))
            strs = [rs('ab', 0, 4) for _ in range(RNG.randint(1, 5))]
            k = 0
            while all(len(x) > k for x in strs) and len({x[k] for x in strs}) == 1:
                k += 1
            self.assertEqual(N['longest_common_prefix'](strs), strs[0][:k])

    def test_cpp(self):
        out = run_cpp(CH, '00_introduction', ('buildFast', 'isAnagram'), """
int main() { cout << buildFast(12) << ' ' << isAnagram("anagram", "nagaram") << isAnagram("rat", "car") << isAnagram("a", "ab") << endl; }
""")
        self.assertEqual(out.split(), ['012345678901', '100'])


class A01(unittest.TestCase):
    def test_all(self):
        N = ns('01_string_manipulation')
        for _ in range(300):
            s = rs('ab  ', 0, 12)
            self.assertEqual(N['reverse_words'](s), ' '.join(s.split()[::-1]))
            strs = [rs('abc', 0, 3) for _ in range(RNG.randint(0, 8))]
            got = sorted(sorted(g) for g in N['group_anagrams'](strs))
            d = {}
            for x in strs:
                d.setdefault(''.join(sorted(x)), []).append(x)
            self.assertEqual(got, sorted(sorted(g) for g in d.values()))
            a, b = rs('abc', 0, 5), None
            b = rs('xyz', len(a), len(a))
            want = len({(x, y) for x, y in zip(a, b)}) == len(set(a)) == len(set(b))
            self.assertEqual(N['is_isomorphic'](a, b), want)
            self.assertEqual(N['is_isomorphic_fast'](a, b), want)
            s = rs('abcdef', 1, 12)
            rows = RNG.randint(1, 5)
            # 暴力：產生每個字元所在的列
            pos, r, step = [], 0, 1
            for _ in s:
                pos.append(r)
                if rows > 1:
                    if r == rows - 1:
                        step = -1
                    elif r == 0:
                        step = 1
                    r += step
            want = ''.join(ch for row in range(rows) for ch, p in zip(s, pos) if p == row)
            self.assertEqual(N['convert'](s, rows), want)
            v1 = '.'.join(str(RNG.randint(0, 3)).zfill(RNG.randint(1, 2)) for _ in range(RNG.randint(1, 3)))
            v2 = '.'.join(str(RNG.randint(0, 3)).zfill(RNG.randint(1, 2)) for _ in range(RNG.randint(1, 3)))
            a1 = [int(x) for x in v1.split('.')]
            a2 = [int(x) for x in v2.split('.')]
            L = max(len(a1), len(a2))
            a1 += [0] * (L - len(a1))
            a2 += [0] * (L - len(a2))
            self.assertEqual(N['compare_version'](v1, v2), (a1 > a2) - (a1 < a2))
            strs = [rs('ab#3', 0, 5) for _ in range(RNG.randint(0, 5))]
            self.assertEqual(N['decode'](N['encode'](strs)), strs)

    def test_atoi(self):
        N = ns('01_string_manipulation')
        cases = {'42': 42, '   -42': -42, '4193 with words': 4193, 'words 987': 0, '-91283472332': -2**31,
                 '91283472332': 2**31 - 1, '2147483647': 2**31 - 1, '-2147483648': -2**31, '2147483648': 2**31 - 1,
                 '+-12': 0, '': 0, '   ': 0, '00000-42a1234': 0, '  +0 123': 0, '-000123': -123}
        for s, want in cases.items():
            self.assertEqual(N['my_atoi'](s), want, s)
        out = run_cpp(CH, '01_string_manipulation', 'myAtoi', """
int main() { for (string s : {"42", "   -42", "-91283472332", "91283472332", "-2147483648", "2147483648", "+-12", ""}) cout << myAtoi(s) << ' '; cout << endl; }
""")
        self.assertEqual(out.split(), ['42', '-42', str(-2**31), str(2**31 - 1), str(-2**31), str(2**31 - 1), '0', '0'])

    def test_cpp_reverse(self):
        out = run_cpp(CH, '01_string_manipulation', 'reverseWords', """
int main() { cout << '[' << reverseWords("  the sky  is blue ") << "][" << reverseWords("a") << "][" << reverseWords("   ") << ']' << endl; }
""")
        self.assertEqual(out.strip(), '[blue is sky the][a][]')


class A02(unittest.TestCase):
    def test_all(self):
        N = ns('02_palindrome')
        for _ in range(400):
            s = rs('aAb1 ,', 0, 8)
            clean = [c.lower() for c in s if c.isalnum()]
            self.assertEqual(N['is_palindrome'](s), clean == clean[::-1])
            s = rs('abc', 0, 8)
            self.assertEqual(N['valid_palindrome'](s), is_pal(s) or any(is_pal(s[:i] + s[i + 1:]) for i in range(len(s))))
            lp = N['longest_palindrome'](s)
            self.assertTrue(is_pal(lp) and lp in s)
            self.assertEqual(len(lp), longest_pal_len(s))
            self.assertEqual(N['count_substrings'](s),
                             sum(1 for i in range(len(s)) for j in range(i + 1, len(s) + 1) if is_pal(s[i:j])))
            self.assertEqual(N['longest_palindrome_subseq'](s), lcs(s, s[::-1]))
            self.assertEqual(N['min_insertions'](s), len(s) - lcs(s, s[::-1]))
            if s:
                parts = N['partition'](s)
                want = []
                for mask in range(1 << (len(s) - 1)):
                    cut, cur = [], s[0]
                    for i in range(1, len(s)):
                        if mask >> (i - 1) & 1:
                            cut.append(cur)
                            cur = s[i]
                        else:
                            cur += s[i]
                    cut.append(cur)
                    if all(is_pal(x) for x in cut):
                        want.append(cut)
                self.assertEqual(sorted(parts), sorted(want))
                self.assertEqual(N['min_cut'](s), min(len(x) for x in want) - 1)

    def test_cpp(self):
        out = run_cpp(CH, '02_palindrome', 'longestPalindrome', """
int main() { for (string s : {"babad", "cbbd", "a", "abacdfgdcaba", "aaaa"}) cout << longestPalindrome(s) << ' '; cout << endl; }
""")
        self.assertEqual(out.split(), ['bab', 'bb', 'a', 'aba', 'aaaa'])


class A03(unittest.TestCase):
    def test_sa(self):
        N = ns('03_suffix_tree')
        for _ in range(400):
            s = rs('ab' if RNG.random() < .5 else 'abc', 0, 14)
            want = sorted(range(len(s)), key=lambda i: s[i:])
            self.assertEqual(N['suffix_array_naive'](s), want)
            self.assertEqual(N['suffix_array'](s), want)
            lcp = N['lcp_array'](s, want)
            for k in range(1, len(s)):
                a, b = s[want[k]:], s[want[k - 1]:]
                h = 0
                while h < min(len(a), len(b)) and a[h] == b[h]:
                    h += 1
                self.assertEqual(lcp[k], h)
            subs = {s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)}
            self.assertEqual(N['count_distinct_substrings'](s), len(subs))
            dup = N['longest_dup_substring'](s)
            best = max((len(x) for x in subs if len(occurrences(s, x)) >= 2), default=0)
            self.assertEqual(len(dup), best)
            if dup:
                self.assertGreaterEqual(len(occurrences(s, dup)), 2)
            a, b = rs('abc', 0, 7), rs('abc', 0, 7)
            got = N['longest_common_substring'](a, b)
            want_len = max((len(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1) if a[i:j] in b), default=0)
            self.assertEqual(len(got), want_len)
            self.assertTrue(got in a and got in b)

    def test_cpp(self):
        out = run_cpp(CH, '03_suffix_tree', 'suffixArray', """
int main() { for (string s : {"banana", "a", "abab", "mississippi"}) { for (int x : suffixArray(s)) cout << x << ','; cout << ' '; } cout << endl; }
""")
        want = [','.join(str(i) for i in sorted(range(len(s)), key=lambda i: s[i:])) + ',' for s in ('banana', 'a', 'abab', 'mississippi')]
        self.assertEqual(out.split(), want)


class A04(unittest.TestCase):
    def test_all(self):
        N = ns('04_edit_distance')
        for _ in range(400):
            a, b = rs('abc', 0, 7), rs('abc', 0, 7)
            self.assertEqual(N['longest_common_subsequence'](a, b), lcs(a, b))
            self.assertEqual(N['min_distance_delete'](a, b), len(a) + len(b) - 2 * lcs(a, b))
            self.assertEqual(N['min_distance'](a, b), edit(a, b))

            @lru_cache(None)
            def ascii_del(i, j):
                if i == len(a):
                    return sum(map(ord, b[j:]))
                if j == len(b):
                    return sum(map(ord, a[i:]))
                if a[i] == b[j]:
                    return ascii_del(i + 1, j + 1)
                return min(ord(a[i]) + ascii_del(i + 1, j), ord(b[j]) + ascii_del(i, j + 1))
            self.assertEqual(N['minimum_delete_sum'](a, b), ascii_del(0, 0))
            self.assertEqual(N['is_one_edit_distance'](a, b), edit(a, b) == 1, (a, b))
            p = rs('ab?*', 0, 5)
            rx = '^' + ''.join('.' if c == '?' else '.*' if c == '*' else c for c in p) + '$'
            self.assertEqual(N['is_match'](a, p), re.match(rx, a, re.S) is not None, (a, p))

    def test_cpp(self):
        out = run_cpp(CH, '04_edit_distance', 'minDistance', """
int main() { cout << minDistance("horse", "ros") << ' ' << minDistance("intention", "execution") << ' ' << minDistance("", "abc") << ' ' << minDistance("abc", "") << endl; }
""")
        self.assertEqual(out.split(), ['3', '5', '3', '3'])


class A05(unittest.TestCase):
    def test_all(self):
        N = ns('05_kmp')
        for _ in range(500):
            p = rs('ab', 1, 8)
            pi = N['prefix_function'](p)
            for i in range(len(p)):
                self.assertEqual(pi[i], max([k for k in range(1, i + 1) if p[:k] == p[i - k + 1:i + 1]], default=0))
            t = rs('ab', 0, 20)
            self.assertEqual(N['kmp_search'](t, p), occurrences(t, p))
            self.assertEqual(N['brute_force_search'](t, p), occurrences(t, p))
            self.assertEqual(N['str_str'](t, p), t.find(p))
            s = rs('ab', 1, 10)
            self.assertEqual(N['repeated_substring_pattern'](s),
                             any(len(s) % L == 0 and s[:L] * (len(s) // L) == s for L in range(1, len(s))))
            self.assertEqual(N['longest_prefix'](s), next((s[:k] for k in range(len(s) - 1, 0, -1) if s[:k] == s[-k:]), ''))
            sp = N['shortest_palindrome'](s)
            self.assertTrue(is_pal(sp) and sp.endswith(s))
            self.assertEqual(len(sp), min(len(s) + i for i in range(len(s) + 1) if is_pal(s[len(s) - i:][::-1] + s)))
            a, b = rs('ab', 1, 4), rs('ab', 1, 8)
            want = next((k for k in range(1, 12) if b in a * k), -1)
            self.assertEqual(N['repeated_string_match'](a, b), want)
        self.assertEqual(N['kmp_search']('abc', ''), [0, 1, 2, 3])

    def test_cpp(self):
        out = run_cpp(CH, '05_kmp', 'prefixFunction', """
int main() { for (int x : kmpSearch("abababcab", "abab")) cout << x << ' '; cout << '|'; for (int x : prefixFunction("ababcabab")) cout << x; cout << endl; }
""")
        self.assertEqual(out.split(), ['0', '2', '|001201234'])


class A06(unittest.TestCase):
    def test_all(self):
        N = ns('06_rabin_karp')
        for _ in range(500):
            t, p = rs('ab', 0, 20), rs('ab', 1, 5)
            self.assertEqual(N['rabin_karp'](t, p), occurrences(t, p))
            self.assertEqual(N['rabin_karp'](t, p, 131, 7), occurrences(t, p))     # 小模數：大量碰撞也要對
            s = rs('ACGT', 0, 40)
            want = sorted({s[i:i + 10] for i in range(len(s) - 9) if len(occurrences(s, s[i:i + 10])) > 1})
            self.assertEqual(sorted(N['find_repeated_dna_sequences'](s)), want)
            if _ == 0:
                self.assertEqual(N['find_repeated_dna_sequences']('A' * 13), ['A' * 10])
                self.assertEqual(sorted(N['find_repeated_dna_sequences']('AAAAACCCCCAAAAACCCCCCAAAAAGGGTTT')), ['AAAAACCCCC', 'CCCCCAAAAA'])
            pats = list({rs('ab', 3, 3) for _ in range(RNG.randint(1, 4))})
            t = rs('ab', 0, 20)
            want = sorted((i, q) for q in pats for i in occurrences(t, q))
            self.assertEqual(sorted(N['multi_pattern_search'](t, pats)), want)
            self.assertEqual(sorted(N['multi_pattern_search'](t, pats, 131, 5)), want)

    def test_cpp(self):
        out = run_cpp(CH, '06_rabin_karp', 'rabinKarp', """
int main() { for (int x : rabinKarp("abracadabra", "abra")) cout << x << ' '; for (int x : rabinKarp("aaaa", "aa")) cout << x << ' '; cout << endl; }
""")
        self.assertEqual(out.split(), ['0', '7', '0', '1', '2'])


class A07(unittest.TestCase):
    def test_all(self):
        N = ns('07_boyer_moore')
        for _ in range(3000):
            t = rs('ab' if RNG.random() < .7 else 'abcd', 0, 20)
            p = rs('ab' if RNG.random() < .7 else 'abcd', 1, 6)
            want = occurrences(t, p)
            self.assertEqual(N['boyer_moore'](t, p), want, (t, p))
            self.assertEqual(N['horspool'](t, p), want, (t, p))
        self.assertEqual(N['boyer_moore']('ab', ''), [0, 1, 2])

    def test_cpp(self):
        out = run_cpp(CH, '07_boyer_moore', 'horspool', """
int main() { for (int x : horspool("here is a simple example example", "example")) cout << x << ' '; for (int x : horspool("aaaa", "aa")) cout << x << ' '; cout << endl; }
""")
        self.assertEqual(out.split(), ['17', '25', '0', '1', '2'])


class A08(unittest.TestCase):
    def test_all(self):
        N = ns('08_z_function')
        for _ in range(500):
            s = rs('ab', 1, 14)
            z = N['z_function'](s)
            for i in range(1, len(s)):
                k = 0
                while i + k < len(s) and s[k] == s[i + k]:
                    k += 1
                self.assertEqual(z[i], k)
            t, p = rs('ab', 0, 20), rs('ab', 1, 5)
            self.assertEqual(N['z_search'](t, p), occurrences(t, p))
            per = next(q for q in range(1, len(s) + 1) if all(s[i] == s[i + q] for i in range(len(s) - q)))
            self.assertEqual(N['smallest_period'](s), per)
            self.assertEqual(N['sum_scores'](s), sum(len(os.path.commonprefix([s, s[i:]])) for i in range(len(s))))
            self.assertEqual(N['longest_prefix_z'](s), next((s[:k] for k in range(len(s) - 1, 0, -1) if s[:k] == s[-k:]), ''))
            k = RNG.randint(1, 4)
            # 暴力：t 秒後剩下 s[t*k:]，其餘任意
            want = next(t for t in range(1, 100) if t * k >= len(s) or s.startswith(s[t * k:]))
            self.assertEqual(N['minimum_time_to_initial_state'](s, k), want)

    def test_cpp(self):
        out = run_cpp(CH, '08_z_function', 'zFunction', """
int main() { for (int x : zFunction("aabcaabxaaz")) cout << x << ' '; cout << endl; }
""")
        self.assertEqual(out.split(), '0 1 0 0 3 1 0 0 2 1 0'.split())


class A09(unittest.TestCase):
    def test_all(self):
        N = ns('09_manacher')
        for _ in range(500):
            s = rs('ab#' if RNG.random() < .2 else 'abc', 0, 12)
            lp = N['longest_palindrome_manacher'](s)
            self.assertTrue(is_pal(lp) and lp in s)
            self.assertEqual(len(lp), longest_pal_len(s))
            self.assertEqual(N['count_palindromes_manacher'](s),
                             sum(1 for i in range(len(s)) for j in range(i + 1, len(s) + 1) if is_pal(s[i:j])))
            if s:
                chk = N['palindrome_checker'](s)
                for l in range(len(s)):
                    for r in range(l, len(s)):
                        self.assertEqual(chk(l, r), is_pal(s[l:r + 1]))

    def test_cpp(self):
        out = run_cpp(CH, '09_manacher', 'manacher', """
int main() { auto d = manacher("abba"); for (int x : d) cout << x << ' '; cout << endl; }
""")
        self.assertEqual(out.split(), '0 1 0 1 4 1 0 1 0'.split())


class A10(unittest.TestCase):
    def test_all(self):
        N = ns('10_string_hashing')
        for _ in range(200):
            s = rs('ab', 1, 15)
            sh = N['StringHash'](s)
            for _ in range(30):
                l1, l2 = RNG.randrange(len(s)), RNG.randrange(len(s))
                L = RNG.randint(0, len(s) - max(l1, l2))
                self.assertEqual(sh.get(l1, l1 + L) == sh.get(l2, l2 + L), s[l1:l1 + L] == s[l2:l2 + L])
            subs = {s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)}
            best = max((len(x) for x in subs if len(occurrences(s, x)) >= 2), default=0)
            dup = N['longest_dup_substring_hash'](s)
            self.assertEqual(len(dup), best)
            self.assertTrue(dup == '' or len(occurrences(s, dup)) >= 2)
            echo = {s[i:j] for i in range(len(s)) for j in range(i + 2, len(s) + 1, 2) if s[i:(i + j) // 2] == s[(i + j) // 2:j]}
            self.assertEqual(N['distinct_echo_substrings'](s), len(echo))
            lcp, compare = N['make_comparator'](s)
            for _ in range(20):
                i, j = RNG.randrange(len(s)), RNG.randrange(len(s))
                self.assertEqual(lcp(i, j), len(os.path.commonprefix([s[i:], s[j:]])))
                self.assertEqual(compare(i, j), (s[i:] > s[j:]) - (s[i:] < s[j:]))

    def test_cpp(self):
        out = run_cpp(CH, '10_string_hashing', 'StringHash', """
int main() {
    string s = "abcabcabd";
    StringHash h(s);
    cout << (h.get(0, 3) == h.get(3, 6)) << (h.get(0, 4) == h.get(3, 7)) << (h.get(0, 6) == h.get(3, 9)) << (h.get(2, 2) == h.get(5, 5)) << endl;
}
""")
        self.assertEqual(out.strip(), '1101')


class A11(unittest.TestCase):
    def test_ac(self):
        N = ns('11_ac_automation')
        for _ in range(300):
            pats = list({rs('abc', 1, 4) for _ in range(RNG.randint(1, 6))})
            t = rs('abc', 0, 25)
            ac = N['AhoCorasick'](pats, 'abc')
            got = sorted(ac.search(t, pats))
            want = sorted((i, pid) for pid, p in enumerate(pats) for i in occurrences(t, p))
            self.assertEqual(got, want)
            sc = N['StreamChecker'](pats)
            for i in range(len(t)):
                self.assertEqual(sc.query(t[i]), any(t[:i + 1].endswith(p) for p in pats))

    def test_subseq(self):
        N = ns('11_ac_automation')

        def is_sub(p, t):
            it = iter(t)
            return all(c in it for c in p)
        for _ in range(300):
            t = rs('abc', 0, 12)
            words = [rs('abc', 0, 5) for _ in range(RNG.randint(1, 6))]
            self.assertEqual(N['num_matching_subseq'](t, words), sum(is_sub(w, t) for w in words))
            self.assertEqual(N['is_subsequence'](words[0], t), is_sub(words[0], t))

    def test_cpp(self):
        out = run_cpp(CH, '11_ac_automation', 'countOccurrences', """
int main() {
    AhoCorasick ac;
    for (string p : {"he", "she", "his", "hers"}) ac.insert(p);
    ac.build();
    AhoCorasick b;
    for (string p : {"a", "aa", "aaa"}) b.insert(p);
    b.build();
    cout << ac.countOccurrences("ahishers") << ' ' << b.countOccurrences("aaaa") << endl;
}
""")
        self.assertEqual(out.split(), ['4', str(4 + 3 + 2)])


class A12(unittest.TestCase):
    def test_rle(self):
        N = ns('12_string_compression')
        for _ in range(300):
            s = rs('ab', 1, 25) if RNG.random() < .8 else 'a' * RNG.randint(1, 120)
            want = ''.join(k + (str(n) if n > 1 else '') for k, n in ((k, len(list(g))) for k, g in itertools.groupby(s)))
            chars = list(s)
            w = N['compress'](chars)
            self.assertEqual(''.join(chars[:w]), want)
        seq = ['1']
        for _ in range(12):
            seq.append(''.join(str(len(list(g))) + k for k, g in itertools.groupby(seq[-1])))
        for n in range(1, 13):
            self.assertEqual(N['count_and_say'](n), seq[n - 1])

    def test_decode_encode(self):
        N = ns('12_string_compression')

        def gen(d):
            parts = []
            for _ in range(RNG.randint(1, 3)):
                if d < 3 and RNG.random() < .4:
                    parts.append(f'{RNG.randint(1, 12)}[{gen(d + 1)}]')
                else:
                    parts.append(rs('ab', 1, 3))
            return ''.join(parts)

        def dec(x):
            while '[' in x:
                x = re.sub(r'(\d+)\[([a-z]*)\]', lambda m: m.group(2) * int(m.group(1)), x)
            return x
        for _ in range(300):
            e = gen(0)
            self.assertEqual(N['decode_string'](e), dec(e))
        for _ in range(150):
            s = rs('ab', 0, 12) if RNG.random() < .6 else rs('ab', 1, 3) * RNG.randint(2, 6)
            enc = N['encode'](s)
            self.assertEqual(dec(enc), s)
            self.assertLessEqual(len(enc), len(s))
        self.assertEqual(len(N['encode']('aaaaaaaaaa')), 5)          # '10[a]' 或 'a9[a]' 都是最短
        self.assertEqual(len(N['encode']('abbbabbbcabbbabbbc')), len('2[2[abbb]c]'))

    def test_1531(self):
        N = ns('12_string_compression')

        def rle_len(x):
            return sum(1 + (len(str(n)) if n > 1 else 0) for n in (len(list(g)) for _, g in itertools.groupby(x)))
        for _ in range(200):
            s = rs('abc' if RNG.random() < .5 else 'ab', 1, 9)
            k = RNG.randint(0, len(s))
            want = min(rle_len(''.join(c for i, c in enumerate(s) if i not in rm))
                       for r in range(k + 1) for rm in map(set, itertools.combinations(range(len(s)), r)))
            self.assertEqual(N['get_length_of_optimal_compression'](s, k), want, (s, k))
        self.assertEqual(N['get_length_of_optimal_compression']('a' * 100, 0), 4)
        self.assertEqual(N['get_length_of_optimal_compression']('a' * 100 + 'b', 1), 4)

    def test_lz77(self):
        N = ns('12_string_compression')
        self.assertEqual(N['lz77_decode']([(0, 0, 'a'), (1, 5, 'b'), (3, 3, '')]), 'aaaaaabaab')
        self.assertEqual(N['lz77_decode']([(0, 0, 'a'), (0, 0, 'b'), (2, 4, 'c')]), 'abababc')

    def test_cpp(self):
        out = run_cpp(CH, '12_string_compression', ('int compress', 'decodeString'), """
int main() {
    vector<char> c = {'a','a','b','b','c','c','c'};
    int w = compress(c);
    cout << string(c.begin(), c.begin() + w) << ' ';
    vector<char> d(12, 'z');
    w = compress(d);
    cout << string(d.begin(), d.begin() + w) << ' ' << decodeString("3[a2[c]]") << ' ' << decodeString("10[x]y") << endl;
}
""")
        self.assertEqual(out.split(), ['a2b2c3', 'z12', 'accaccacc', 'xxxxxxxxxxy'])


if __name__ == '__main__':
    unittest.main(verbosity=1)
