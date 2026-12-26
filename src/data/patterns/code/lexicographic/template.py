def remove_k_digits(num, k):
    """移掉 k 位數字，讓剩下的數最小（LC 402）。

    貪心：前面的位數影響最大，所以看到「前一個比現在大」，就把前一個刪掉。
    """
    stack = []
    for ch in num:                                # @loop 依序看每個數字
        while k and stack and stack[-1] > ch:     # @check 堆疊頂端比現在大：刪掉堆疊頂端，數字會變小
            stack.pop()                           # @pop
            k -= 1
        stack.append(ch)                          # @push
    if k:
        stack = stack[:-k]                        # @done 還沒刪完（數字本來就遞增）：從尾巴刪
    return ''.join(stack).lstrip('0') or '0'
