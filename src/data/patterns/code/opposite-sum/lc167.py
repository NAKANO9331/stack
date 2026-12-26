def two_sum(numbers, target):
    left, right = 0, len(numbers) - 1
    while left < right:
        s = numbers[left] + numbers[right]
        if s == target:
            return [left + 1, right + 1]      # 題目的下標從 1 開始
        if s < target:
            left += 1
        else:
            right -= 1
    return []
