def reverse_list(head):
    """反轉鏈結串列。（ListNode 由 LeetCode 提供：val、next）"""
    prev = None
    cur = head
    while cur:                                    # @loop 還有節點沒處理
        nxt = cur.next                            # @save 先把「下一個」記起來，箭頭一轉向就找不到它了
        cur.next = prev                           # @flip 把箭頭轉向：改指回前一個節點
        prev = cur                                # @advance prev、cur 各往前一步
        cur = nxt                                 # @advance
    return prev                                   # @done prev 就是新的頭
