def shifting_letters(s, shifts):
    n = len(s)
    diff = [0] * (n + 1)
    for start, end, direction in shifts:
        v = 1 if direction == 1 else -1            # 往後移 +1，往前移 -1
        diff[start] += v
        diff[end + 1] -= v
    res = []
    cur = 0
    for i, ch in enumerate(s):
        cur += diff[i]                             # 第 i 個字母被移動的總次數
        res.append(chr((ord(ch) - 97 + cur) % 26 + 97))
    return ''.join(res)
