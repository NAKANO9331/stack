def most_competitive(nums, k):
    stack = []
    n = len(nums)
    for i, x in enumerate(nums):
        # 堆疊頂端比較大，而且「刪掉它之後剩下的數還湊得滿 k 個」，才能刪
        while stack and stack[-1] > x and len(stack) - 1 + (n - i) >= k:
            stack.pop()
        if len(stack) < k:
            stack.append(x)
    return stack
