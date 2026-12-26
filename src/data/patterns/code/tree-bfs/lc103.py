from collections import deque


def zigzag_level_order(root):
    if root is None:
        return []
    res, queue, left_to_right = [], deque([root]), True
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        res.append(level if left_to_right else level[::-1])   # 方向交替：奇數層反過來
        left_to_right = not left_to_right
    return res
