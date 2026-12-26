def subarrays_div_by_k(nums, k):
    count = {0: 1}
    s = ans = 0
    for x in nums:
        s = (s + x) % k                            # 只記餘數；Python 的 % 對負數也回非負數
        ans += count.get(s, 0)                     # 餘數相同的兩個前綴，中間那段的和就能被 k 整除
        count[s] = count.get(s, 0) + 1
    return ans
