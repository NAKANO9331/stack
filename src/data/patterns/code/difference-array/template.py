def apply_range_adds(n, updates):
    """長度 n 的陣列，全為 0；每個 (l, r, v) 把 [l, r] 都加上 v，回傳最後的陣列。

    差分：diff[i] = a[i] - a[i-1]。區間加只要改兩個位置，最後再用前綴和還原。
    """
    diff = [0] * (n + 1)                           # 多一格，r + 1 == n 時才不會越界
    for l, r, v in updates:                        # @loop 每個操作只花 O(1)
        diff[l] += v                               # @add 從 l 開始，後面的人都多 v
        diff[r + 1] -= v                           # @cancel 到 r + 1 把多出來的 v 扣掉
    res = []
    cur = 0
    for i in range(n):
        cur += diff[i]                             # @restore 用前綴和還原每一格的值
        res.append(cur)
    return res                                     # @done
