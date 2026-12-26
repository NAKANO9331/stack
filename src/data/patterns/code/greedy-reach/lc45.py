def jump(nums):
    jumps = end = far = 0                         # end：目前這一跳最遠到哪；far：再多跳一次最遠到哪
    for i in range(len(nums) - 1):
        far = max(far, i + nums[i])
        if i == end:                              # 走到這一跳的盡頭，一定要再跳一次
            jumps += 1
            end = far
    return jumps
