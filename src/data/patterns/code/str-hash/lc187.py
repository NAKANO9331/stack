def find_repeated_dna_sequences(s):
    seen, res = set(), set()
    for i in range(len(s) - 9):
        sub = s[i:i + 10]                         # 固定長度 10 的子字串
        if sub in seen:
            res.add(sub)
        seen.add(sub)
    return list(res)
