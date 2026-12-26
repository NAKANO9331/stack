def str_str(text, pattern):
    """pattern 在 text 裡第一次出現的位置；找不到回傳 −1。（KMP）"""
    if not pattern:
        return 0
    pi = [0] * len(pattern)                       # pi[i]：pattern[0..i] 的「最長相同前後綴」長度（失配時，往回退到哪）
    k = 0
    for i in range(1, len(pattern)):
        while k and pattern[i] != pattern[k]:
            k = pi[k - 1]
        if pattern[i] == pattern[k]:
            k += 1
        pi[i] = k
    k = 0                                         # k：目前已經配對成功的長度
    for i, ch in enumerate(text):                 # @loop text 的指標 i 只往前走，絕不回頭
        while k and ch != pattern[k]:             # @fallback 失配：k 退回 pi[k − 1]，不用從頭比
            k = pi[k - 1]
        if ch == pattern[k]:                      # @match 配對成功一個字
            k += 1
        if k == len(pattern):
            return i - k + 1                      # @done 整個 pattern 都配到了
    return -1
