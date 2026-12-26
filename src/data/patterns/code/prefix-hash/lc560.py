def subarray_sum(nums, k):
    count = {0: 1}
    s = ans = 0
    for x in nums:
        s += x
        ans += count.get(s - k, 0)                 # 雜湊表存「前綴和 -> 出現次數」
        count[s] = count.get(s, 0) + 1
    return ans
