def remove_duplicate_letters(s):
    last = {c: i for i, c in enumerate(s)}        # 每個字母最後一次出現的位置
    stack = []
    in_stack = set()
    for i, c in enumerate(s):
        if c in in_stack:
            continue                              # 已經在答案裡的字母，不用再放
        while stack and stack[-1] > c and last[stack[-1]] > i:   # 堆疊頂端比較大，而且後面還會再出現：可以先刪
            in_stack.remove(stack.pop())
        stack.append(c)
        in_stack.add(c)
    return ''.join(stack)
