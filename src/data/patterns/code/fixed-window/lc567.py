def check_inclusion(s1, s2):
    k = len(s1)
    need = [0] * 26                   # s1 每個字母需要幾個
    for ch in s1:
        need[ord(ch) - 97] += 1
    window = [0] * 26                 # 視窗內每個字母有幾個
    for right, ch in enumerate(s2):
        window[ord(ch) - 97] += 1     # 右端進
        left = right - k + 1
        if left < 0:
            continue
        if window == need:            # 字母計數完全相同 = 互為排列
            return True
        window[ord(s2[left]) - 97] -= 1   # 左端出
    return False
