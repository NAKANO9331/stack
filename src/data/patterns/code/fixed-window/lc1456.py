def max_vowels(s, k):
    vowels = set('aeiou')
    count = best = 0
    for right, ch in enumerate(s):
        if ch in vowels:
            count += 1                # 右端進
        left = right - k + 1
        if left < 0:
            continue
        best = max(best, count)
        if s[left] in vowels:
            count -= 1                # 左端出
    return best
