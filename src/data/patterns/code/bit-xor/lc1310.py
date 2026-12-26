def xor_queries(arr, queries):
    pre = [0]
    for x in arr:
        pre.append(pre[-1] ^ x)                   # 前綴異或：和前綴和一樣的想法，異或是自己的反運算
    return [pre[r + 1] ^ pre[l] for l, r in queries]
