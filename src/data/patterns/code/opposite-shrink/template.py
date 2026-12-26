def max_area(height):
    """盛最多水的容器：兩端往中間收，每次移動較矮的那一端。"""
    left, right = 0, len(height) - 1
    best = 0
    while left < right:                                       # @loop 兩端還沒碰頭
        area = min(height[left], height[right]) * (right - left)   # @calc 目前這一對圍出的面積
        best = max(best, area)                                # @update 更新最大面積
        if height[left] < height[right]:
            left += 1                                         # @left 左邊較矮：它是瓶頸，換掉它才有機會變大
        else:
            right -= 1                                        # @right 右邊較矮（或一樣高）：換掉右端
    return best                                               # @done
