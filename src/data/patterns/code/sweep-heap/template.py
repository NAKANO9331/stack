import heapq


def min_meeting_rooms(intervals):
    """同時進行的會議最多有幾場 = 至少需要幾間會議室。"""
    ends = []                                     # 最小堆積：每間「使用中」會議室的結束時間
    for start, end in sorted(intervals):          # @loop 依開始時間，依序看每場會議
        if ends and ends[0] <= start:             # @check 最早結束的那間已經空出來了
            heapq.heappop(ends)                   # @pop 沿用那間會議室（把舊的結束時間拿掉）
        heapq.heappush(ends, end)                 # @push 這場會議佔用一間，記下它的結束時間
    return len(ends)                              # @done 堆積裡剩幾間，就用了幾間
