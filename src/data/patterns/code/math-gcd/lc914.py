from collections import Counter


def has_groups_size_x(deck):
    g = 0
    for c in Counter(deck).values():
        a, b = g, c
        while b:
            a, b = b, a % b
        g = a                                     # 每種牌的張數的最大公因數
    return g >= 2
