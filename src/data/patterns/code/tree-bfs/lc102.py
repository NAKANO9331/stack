from collections import deque


def level_order(root):
    """二元樹的層序走訪。（TreeNode 由 LeetCode 提供：val、left、right）"""
    if root is None:
        return []
    res, queue = [], deque([root])
    while queue:                                  # 佇列裡還有節點：還有一層沒處理
        level = []
        for _ in range(len(queue)):               # 現在佇列裡的節點，剛好就是「同一層」：這一輪處理完
            node = queue.popleft()                # 取出一個節點
            level.append(node.val)
            if node.left:                         # 它的子節點，放進佇列（屬於下一層）
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        res.append(level)
    return res
