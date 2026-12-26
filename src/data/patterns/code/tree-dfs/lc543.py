def diameter_of_binary_tree(root):
    best = 0

    def depth(node):
        nonlocal best
        if node is None:
            return 0
        l = depth(node.left)
        r = depth(node.right)
        best = max(best, l + r)                   # 經過這個節點的最長路徑（邊數）：左邊深度 + 右邊深度
        return max(l, r) + 1                      # 回傳給上一層的是「只能選一邊」往上延伸的深度

    depth(root)
    return best
