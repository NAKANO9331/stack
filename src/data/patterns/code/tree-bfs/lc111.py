from collections import deque


def min_depth(root):
    if root is None:
        return 0
    queue = deque([root])
    depth = 0
    while queue:
        depth += 1
        for _ in range(len(queue)):
            node = queue.popleft()
            if node.left is None and node.right is None:   # BFS 第一次碰到葉節點，就是最淺的
                return depth
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
