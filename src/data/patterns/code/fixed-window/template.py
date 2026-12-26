def fixed_window(items, k, window, better=max):
    """定長視窗：視窗長度固定為 k，每次整體右移一格。

    window 需要提供三個方法：
        add(x)     右端元素進入視窗，更新視窗狀態
        remove(x)  左端元素離開視窗，更新視窗狀態
        value()    讀出目前視窗的值（和、計數、是否滿足條件……）
    """
    ans = None
    for right, x in enumerate(items):
        window.add(x)                       # @add    右端元素進視窗
        left = right - k + 1
        if left < 0:                        # @check  視窗還沒長到 k，先繼續填
            continue
        v = window.value()                  # @update 視窗剛好 k 格，更新答案
        ans = v if ans is None else better(ans, v)
        window.remove(items[left])          # @shrink 左端元素離開，準備下一輪
    return ans
