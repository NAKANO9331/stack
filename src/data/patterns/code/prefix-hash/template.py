def subarray_sum(nums, k):
    """和為 k 的連續子陣列個數（LC 560）。

    子陣列 (j, i] 的和 = s[i] - s[j]，要等於 k，就是 s[j] = s[i] - k。
    所以對每個 i，只要問「前面有幾個前綴和等於 s[i] - k」。
    """
    count = {0: 1}                                 # 空前綴的和是 0，出現過 1 次
    s = 0
    ans = 0
    for x in nums:                                 # @loop 一格一格往右
        s += x                                     # @prefix s 是目前的前綴和
        ans += count.get(s - k, 0)                 # @query 以這格結尾，有幾個起點讓子陣列和 = k
        count[s] = count.get(s, 0) + 1             # @store 把目前的前綴和記進去，給後面的人用
    return ans                                     # @done
