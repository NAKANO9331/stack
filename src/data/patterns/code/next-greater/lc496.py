def next_greater_element(nums1, nums2):
    greater = {}                                  # 值 -> 它在 nums2 裡的下一個更大元素
    stack = []
    for x in nums2:
        while stack and stack[-1] < x:
            greater[stack.pop()] = x              # 堆疊裡存值就夠了（元素不重複）
        stack.append(x)
    return [greater.get(x, -1) for x in nums1]
