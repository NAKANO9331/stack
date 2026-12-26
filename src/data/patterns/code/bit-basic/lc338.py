def count_bits(n):
    ans = [0] * (n + 1)
    for i in range(1, n + 1):
        ans[i] = ans[i & (i - 1)] + 1             # i 比「清掉最右邊的 1」的那個數，剛好多一個 1
    return ans
