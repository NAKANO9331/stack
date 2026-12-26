def reverse_between(head, left, right):
    dummy = ListNode(0, head)
    pre = dummy
    for _ in range(left - 1):
        pre = pre.next                            # pre：要反轉的區段的「前一個」節點
    cur = pre.next                                # cur 會一直是區段裡「原本的第一個」，最後變成區段的尾
    for _ in range(right - left):
        nxt = cur.next                            # 把 cur 後面的節點，一個一個「插到 pre 後面」
        cur.next = nxt.next
        nxt.next = pre.next
        pre.next = nxt
    return dummy.next
