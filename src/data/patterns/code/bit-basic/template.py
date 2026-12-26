def hamming_weight(n):
    """二進位裡有幾個 1？"""
    count = 0
    while n:                                      # @loop 還有 1 沒清掉
        n &= n - 1                                # @drop n & (n − 1)：剛好把「最右邊的 1」變成 0
        count += 1                                # @drop 清掉一個，就多算一個
    return count                                  # @done
