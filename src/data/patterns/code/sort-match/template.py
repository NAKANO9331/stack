def find_content_children(g, s):
    """g：每個孩子的胃口，s：每塊餅乾的大小。一塊餅乾只能給一個孩子，最多能滿足幾個孩子？"""
    g = sorted(g)                                 # 胃口由小到大
    s = sorted(s)                                 # 餅乾由小到大
    i = 0                                         # i：下一個還沒被滿足、胃口最小的孩子
    for x in s:                                   # @loop 依序看每塊餅乾（由小到大）
        if i < len(g) and g[i] <= x:              # @check 這塊餅乾夠不夠餵「胃口最小」的孩子？
            i += 1                                # @assign 夠：餵他，換下一個孩子
    return i                                      # @done 餵飽了幾個
