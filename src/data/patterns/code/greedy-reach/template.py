def can_jump(nums):
    """每個位置的數字是「最多能往右跳幾格」，能不能從第 0 格跳到最後一格？"""
    far = 0                                       # 目前最遠能到的位置
    for i, x in enumerate(nums):                  # @loop 依序走到每個位置
        if i > far:                               # @check 這個位置根本到不了
            return False                          # @done 後面也都到不了
        far = max(far, i + x)                     # @update 從這裡出發，最遠能到哪
    return True                                   # @done 每個位置都到得了
