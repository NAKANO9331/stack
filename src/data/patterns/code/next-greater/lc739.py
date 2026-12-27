def daily_temperatures(temperatures):
    ans = [0] * len(temperatures)
    stack = []                                    # 存索引，溫度由底到頂遞減
    for i, t in enumerate(temperatures):
        while stack and temperatures[stack[-1]] < t:
            j = stack.pop()
            ans[j] = i - j                        # 記的是「要等幾天」，不是索引
        stack.append(i)
    return ans
