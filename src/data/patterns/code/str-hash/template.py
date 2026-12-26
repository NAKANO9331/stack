def repeated_substrings(s, k):
    """長度為 k 的子字串裡，出現超過一次的有哪些？（用集合記住看過的）"""
    seen, res = set(), []
    for i in range(len(s) - k + 1):               # @loop 視窗每次右移一格
        sub = s[i:i + k]
        if sub in seen:                           # @check 這個子字串以前看過嗎？
            if sub not in res:
                res.append(sub)                   # @repeat 看過：它是重複的子字串
        else:
            seen.add(sub)                         # @record 沒看過：記起來
    return res                                    # @done
