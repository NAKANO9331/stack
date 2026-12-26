def max_depth(root):
    """二元樹的最大深度。（TreeNode 由 LeetCode 提供：val、left、right）"""
    if root is None:                              # @base 空樹：深度是 0（遞迴到底的地方）
        return 0
    left = max_depth(root.left)                   # @left 先請左子樹回報它的深度
    right = max_depth(root.right)                 # @right 再請右子樹回報
    return max(left, right) + 1                   # @combine 合併：較深的那邊，再加上自己這一層
