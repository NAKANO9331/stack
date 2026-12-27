def lowest_common_ancestor(root, p, q):
    if root is None or root is p or root is q:    # 碰到空，或碰到 p、q 其中一個：直接回報
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    if left and right:                            # p、q 分別在左右兩邊：這個節點就是最近共同祖先
        return root
    return left or right                          # 都在同一邊：把那邊找到的往上回報
