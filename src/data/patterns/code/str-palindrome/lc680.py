def valid_palindrome(s):
    def is_pal(l, r):
        while l < r and s[l] == s[r]:
            l += 1
            r -= 1
        return l >= r

    l, r = 0, len(s) - 1
    while l < r and s[l] == s[r]:                 # 從兩端往中間比
        l += 1
        r -= 1
    if l >= r:
        return True
    return is_pal(l + 1, r) or is_pal(l, r - 1)   # 第一次失配：刪左邊或刪右邊，剩下的必須是回文
