from collections import Counter


def max_freq(s, max_letters, min_size, max_size):
    # 出現次數最多的子字串，一定可以用「最短的長度 min_size」取到（更長的字串出現次數不會更多）
    cnt = Counter()
    for i in range(len(s) - min_size + 1):
        sub = s[i:i + min_size]
        if len(set(sub)) <= max_letters:
            cnt[sub] += 1
    return max(cnt.values(), default=0)
