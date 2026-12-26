def is_palindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        if not s[left].isalnum():
            left += 1                         # 不是字母或數字，跳過
        elif not s[right].isalnum():
            right -= 1
        elif s[left].lower() != s[right].lower():
            return False                      # 兩端不同，一定不是回文
        else:
            left += 1                         # 相同，兩端同時往中間
            right -= 1
    return True
