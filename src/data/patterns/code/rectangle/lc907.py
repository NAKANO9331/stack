def sum_subarray_mins(arr):
    MOD = 10**9 + 7
    stack = []
    total = 0
    for i, x in enumerate(arr + [0]):             # 元素都 >= 1，補 0 一定能把堆疊彈光
        while stack and arr[stack[-1]] >= x:      # 左邊用「嚴格更小」、右邊用「更小或相等」，避免重複算
            j = stack.pop()
            left = stack[-1] if stack else -1
            total += arr[j] * (j - left) * (i - j)    # arr[j] 當最小值的子陣列有 (j-left)*(i-j) 個
        stack.append(i)
    return total % MOD
