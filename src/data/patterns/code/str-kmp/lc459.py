def repeated_substring_pattern(s):
    n = len(s)
    pi = [0] * n
    k = 0
    for i in range(1, n):
        while k and s[i] != s[k]:
            k = pi[k - 1]
        if s[i] == s[k]:
            k += 1
        pi[i] = k
    p = n - pi[-1]                                # 最小的重複單位長度
    return pi[-1] > 0 and n % p == 0
