def longest_palindrome(s):
    """最長的回文子字串。（中心擴展：每個中心往兩邊長）"""
    best_l, best_r = 0, 0
    for center in range(2 * len(s) - 1):          # @loop 中心共 2n − 1 個：n 個字，加上 n − 1 個字與字之間
        l, r = center // 2, center // 2 + center % 2
        while l >= 0 and r < len(s) and s[l] == s[r]:   # @expand 兩邊一樣，就繼續往外長
            l -= 1
            r += 1
        if r - l - 1 > best_r - best_l + 1:       # @record 這個中心長出來的回文更長
            best_l, best_r = l + 1, r - 1
    return s[best_l:best_r + 1]                   # @done
