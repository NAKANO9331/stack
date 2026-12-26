def can_complete_circuit(gas, cost):
    if sum(gas) < sum(cost):                      # 總油量不夠，怎麼繞都不行
        return -1
    start = tank = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:                              # 從 start 出發到不了 i + 1：start 到 i 之間的點都不可能是起點
            start = i + 1
            tank = 0
    return start
