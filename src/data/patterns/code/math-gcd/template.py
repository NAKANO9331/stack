def gcd(a, b):
    """輾轉相除法：最大公因數。"""
    while b:                                      # @loop 還沒除到整除
        a, b = b, a % b                           # @step gcd(a, b) = gcd(b, a % b)
    return a                                      # @done
