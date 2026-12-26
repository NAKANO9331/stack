from collections import deque


def maximum_robots(charge_times, running_costs, budget):
    dq = deque()                                  # 維護視窗內 chargeTimes 的最大值
    total = 0                                     # 視窗內 runningCosts 的和
    left = 0
    best = 0
    for right, c in enumerate(charge_times):
        while dq and charge_times[dq[-1]] <= c:
            dq.pop()
        dq.append(right)
        total += running_costs[right]
        # 成本 = 最大充電時間 + 視窗長度 * 執行成本總和；超過預算就縮左端
        while dq and charge_times[dq[0]] + (right - left + 1) * total > budget:
            total -= running_costs[left]
            if dq[0] == left:
                dq.popleft()
            left += 1
        best = max(best, right - left + 1)
    return best
