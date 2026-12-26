def merge_two_lists(a, b):
    dummy = tail = ListNode(0)                    # 虛擬頭：不用特判「結果的第一個節點是誰」
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next              # 小的接到後面，那一條往前一步
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b                            # 其中一條用完了，剩下的整條直接接上
    return dummy.next
