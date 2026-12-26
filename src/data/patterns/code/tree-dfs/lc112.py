def has_path_sum(root, target):
    if root is None:
        return False
    if root.left is None and root.right is None:  # 葉節點：剩下的目標值剛好等於它嗎？
        return root.val == target
    rest = target - root.val                      # 由上往下傳「還需要多少」
    return has_path_sum(root.left, rest) or has_path_sum(root.right, rest)
