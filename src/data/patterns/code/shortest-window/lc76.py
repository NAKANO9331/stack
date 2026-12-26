def min_window(s, t):
    need = {}
    for ch in t:
        need[ch] = need.get(ch, 0) + 1
    missing = len(need)               # 還有幾種字元的數量沒湊夠
    have = {}
    left = 0
    best = (float('inf'), 0)          # (長度, 起點)
    for right, ch in enumerate(s):
        if ch in need:
            have[ch] = have.get(ch, 0) + 1        # 右端進
            if have[ch] == need[ch]:
                missing -= 1
        while missing == 0:           # 全部湊齊 = 合法，盡量縮
            if right - left + 1 < best[0]:
                best = (right - left + 1, left)   # 縮之前先記錄
            d = s[left]
            if d in need:
                if have[d] == need[d]:
                    missing += 1
                have[d] -= 1          # 左端出
            left += 1
    return "" if best[0] == float('inf') else s[best[1]:best[1] + best[0]]
