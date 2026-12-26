def subarrays_with_k_distinct(nums, k):
    def at_most(m):                   # 不同整數「至多」m 種的子陣列個數
        count = {}
        total = left = 0
        for right, x in enumerate(nums):
            count[x] = count.get(x, 0) + 1        # 右端進
            while len(count) > m:                 # 種類太多 = 不合法
                y = nums[left]
                count[y] -= 1                     # 左端出
                if count[y] == 0:
                    del count[y]
                left += 1
            total += right - left + 1
        return total
    # 恰好 k 種 = 至多 k 種 - 至多 (k-1) 種
    return at_most(k) - at_most(k - 1)
