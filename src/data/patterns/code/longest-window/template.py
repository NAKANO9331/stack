def longest_window(items, window):
    """不定長視窗，求最長：盡量往右擴張，不合法才縮。

    window 需要提供三個方法：
        add(x)     右端元素進入視窗，更新視窗狀態
        remove(x)  左端元素離開視窗，更新視窗狀態
        valid()    視窗目前是否合法
    前提：合法的視窗縮小後仍然合法（條件有單調性）。
    """
    left = 0
    best = 0
    for right, x in enumerate(items):
        window.add(x)                       # @add    右端元素進視窗
        while not window.valid():           # @check  不合法就一直縮
            window.remove(items[left])      # @shrink 左端元素離開
            left += 1  # @shrink
        best = max(best, right - left + 1)  # @update 此時視窗合法，更新最長
    return best
