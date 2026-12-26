def trap(height):
    left, right = 0, len(height) - 1
    left_max = right_max = 0                  # 兩端各自「到目前為止」的最高牆
    water = 0
    while left < right:
        if height[left] < height[right]:      # 左邊較矮：左邊的水位由 left_max 決定
            left_max = max(left_max, height[left])
            water += left_max - height[left]
            left += 1
        else:                                 # 右邊較矮（或一樣高）：右邊的水位由 right_max 決定
            right_max = max(right_max, height[right])
            water += right_max - height[right]
            right -= 1
    return water
