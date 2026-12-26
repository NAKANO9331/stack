// 不定長視窗，求最長：盡量往右擴張，不合法才縮。
// Window 需要提供：add(x)、remove(x)、valid()
// 前提：合法的視窗縮小後仍然合法（條件有單調性）。
template <class Window>
int longestWindow(const vector<int>& items, Window& window) {
    int left = 0, best = 0;
    for (int right = 0; right < (int)items.size(); right++) {
        window.add(items[right]);               // 右端元素進視窗
        while (!window.valid()) {               // 不合法就一直縮
            window.remove(items[left]);         // 左端元素離開
            left++;
        }
        best = max(best, right - left + 1);     // 此時視窗合法，更新最長
    }
    return best;
}
