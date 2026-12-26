def count_primes(n):
    """小於 n 的質數有幾個？（埃氏篩）"""
    if n < 3:
        return 0
    is_prime = [True] * n
    is_prime[0] = is_prime[1] = False
    p = 2
    while p * p < n:                              # @loop 只需要檢查到 √n
        if is_prime[p]:                           # @check p 還沒被劃掉，所以 p 是質數
            for m in range(p * p, n, p):          # @mark 劃掉 p 的倍數（從 p² 開始，更小的倍數早被劃掉了）
                is_prime[m] = False
        p += 1
    return sum(is_prime)                          # @done
