def length_of_longest_substring(s):
    count = {}                        # 視窗內每個字元出現幾次
    left = best = 0
    for right, ch in enumerate(s):
        count[ch] = count.get(ch, 0) + 1          # 右端進
        while count[ch] > 1:                      # 出現重複 = 不合法
            count[s[left]] -= 1                   # 左端出
            left += 1
        best = max(best, right - left + 1)
    return best
