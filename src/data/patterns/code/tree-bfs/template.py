from collections import deque


def level_order(root):
    """二元樹的層序遍歷。（TreeNode 由 LeetCode 提供：val、left、right）"""
    if root is None:
        return []
    res, queue = [], deque([root])
    while queue:                                  # @loop 佇列裡還有節點：還有一層沒處理
        level = []
        for _ in range(len(queue)):               # @level 現在佇列裡的節點，剛好就是「同一層」：這一輪處理完
            node = queue.popleft()                # @visit 取出一個節點
            level.append(node.val)                # @visit
            if node.left:                         # @push 它的子節點，放進佇列（屬於下一層）
                queue.append(node.left)           # @push
            if node.right:                        # @push
                queue.append(node.right)          # @push
        res.append(level)
    return res                                    # @done
