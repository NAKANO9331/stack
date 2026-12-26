def count_window(items, window):
    """不定長視窗，數子陣列個數：固定右端點，數有幾個合法的左端點。

    window 需要提供三個方法：
        add(x)     右端元素進入視窗，更新視窗狀態
        remove(x)  左端元素離開視窗，更新視窗狀態
        valid()    視窗目前是否合法
    前提：合法的視窗縮小後仍然合法（條件有單調性）。
    """
    left = 0
    total = 0
    for right, x in enumerate(items):
        window.add(x)                       # @add    右端元素進視窗
        while not window.valid():           # @check  不合法就一直縮
            window.remove(items[left])      # @shrink 左端元素離開
            left += 1  # @shrink
        total += right - left + 1           # @update 以 right 結尾的合法子陣列有 right-left+1 個
    return total
