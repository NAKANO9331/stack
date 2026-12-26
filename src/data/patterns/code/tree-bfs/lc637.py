from collections import deque


def average_of_levels(root):
    res, queue = [], deque([root])
    while queue:
        n = len(queue)
        total = 0
        for _ in range(n):
            node = queue.popleft()
            total += node.val
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        res.append(total / n)                     # 一層處理完：平均 = 總和 / 這一層的個數
    return res
