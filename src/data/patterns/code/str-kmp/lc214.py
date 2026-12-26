def shortest_palindrome(s):
    t = s + "#" + s[::-1]                         # 找 s 最長的「回文前綴」：s 與它的反轉串的最長相同前後綴
    pi = [0] * len(t)
    k = 0
    for i in range(1, len(t)):
        while k and t[i] != t[k]:
            k = pi[k - 1]
        if t[i] == t[k]:
            k += 1
        pi[i] = k
    return s[pi[-1]:][::-1] + s                   # 剩下的部分反轉後補到前面
