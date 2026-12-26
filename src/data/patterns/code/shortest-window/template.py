def shortest_window(items, window):
    """不定長視窗，求最短：視窗一合法就盡量縮，縮之前先記錄。

    window 需要提供三個方法：
        add(x)     右端元素進入視窗，更新視窗狀態
        remove(x)  左端元素離開視窗，更新視窗狀態
        valid()    視窗目前是否合法
    前提：合法的視窗擴大後仍然合法（條件有單調性）。
    """
    left = 0
    best = float('inf')
    for right, x in enumerate(items):
        window.add(x)                           # @add    右端元素進視窗
        while window.valid():                   # @check  還合法就盡量縮
            best = min(best, right - left + 1)  # @update 縮之前先記錄最短
            window.remove(items[left])          # @shrink 左端元素離開
            left += 1  # @shrink
    return 0 if best == float('inf') else best
