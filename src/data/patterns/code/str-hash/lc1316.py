def distinct_echo_substrings(text):
    n = len(text)
    seen = set()
    for L in range(1, n // 2 + 1):                # 前後各一半的長度
        run = 0
        for i in range(n - L):
            run = run + 1 if text[i] == text[i + L] else 0   # 連續幾個位置「和 L 之後的字一樣」
            if run == L:                          # 連續 L 個一樣，就構成 a + a 的形式
                seen.add(text[i - L + 1:i + 1])
                run -= 1
    return len(seen)
