def max_sum_min_product(nums):
    pre = [0]
    for x in nums:
        pre.append(pre[-1] + x)                   # 前綴和：區間和 O(1)
    stack = []
    best = 0
    for i, x in enumerate(nums + [0]):            # 元素都 >= 1，補 0 當哨兵
        while stack and nums[stack[-1]] >= x:
            j = stack.pop()
            left = stack[-1] if stack else -1
            best = max(best, nums[j] * (pre[i] - pre[left + 1]))   # nums[j] 當最小值，區間 (left, i)
        stack.append(i)
    return best % (10**9 + 7)                     # 取餘數要放到最後，不然比較大小會出錯
