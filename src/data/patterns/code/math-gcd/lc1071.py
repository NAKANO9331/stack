def gcd_of_strings(str1, str2):
    if str1 + str2 != str2 + str1:                # 有共同的「基本單位」，前後相接的順序才不影響
        return ""
    a, b = len(str1), len(str2)
    while b:
        a, b = b, a % b
    return str1[:a]                               # 長度的最大公因數，就是答案的長度
