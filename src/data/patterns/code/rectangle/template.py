def largest_rectangle(heights):
    """柱狀圖中最大的矩形（LC 84）：每根柱子當「最矮的那根」，找左右第一個更矮的位置。"""
    stack = []                                    # 存下標；高度由底到頂遞增
    best = 0
    for i, h in enumerate(heights + [0]):         # @loop 末尾補一根高度 0，把堆疊裡剩下的全部彈光
        while stack and heights[stack[-1]] >= h:  # @check 現在這根不比堆疊頂端高：堆疊頂端的右邊界就是 i
            height = heights[stack.pop()]         # @pop 堆疊頂端當最矮的那根
            left = stack[-1] if stack else -1     # @calc 左邊界是彈出後的新堆疊頂端
            width = i - left - 1                  # @calc 左右邊界之間的寬度
            best = max(best, height * width)      # @record 更新最大面積
        stack.append(i)                           # @push
    return best                                   # @done
