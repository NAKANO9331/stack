from collections import deque


def longest_subarray(nums, limit):
    max_q, min_q = deque(), deque()               # 一個維護視窗最大值，一個維護最小值
    left = 0
    best = 0
    for right, x in enumerate(nums):
        while max_q and nums[max_q[-1]] <= x:
            max_q.pop()
        max_q.append(right)
        while min_q and nums[min_q[-1]] >= x:
            min_q.pop()
        min_q.append(right)
        while nums[max_q[0]] - nums[min_q[0]] > limit:   # 不合法：縮左端
            left += 1
            if max_q[0] < left:
                max_q.popleft()
            if min_q[0] < left:
                min_q.popleft()
        best = max(best, right - left + 1)
    return best
