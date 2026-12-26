from collections import deque


def right_side_view(root):
    if root is None:
        return []
    res, queue = [], deque([root])
    while queue:
        n = len(queue)
        for i in range(n):
            node = queue.popleft()
            if i == n - 1:                        # 這一層的最後一個，就是從右邊看到的那個
                res.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
    return res
