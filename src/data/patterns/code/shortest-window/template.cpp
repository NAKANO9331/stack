// 不定長視窗，求最短：視窗一合法就盡量縮，縮之前先記錄。
// Window 需要提供：add(x)、remove(x)、valid()
// 前提：合法的視窗擴大後仍然合法（條件有單調性）。
template <class Window>
int shortestWindow(const vector<int>& items, Window& window) {
    int left = 0, best = INT_MAX;
    for (int right = 0; right < (int)items.size(); right++) {
        window.add(items[right]);                       // 右端元素進視窗
        while (window.valid()) {                        // 還合法就盡量縮
            best = min(best, right - left + 1);         // 縮之前先記錄最短
            window.remove(items[left]);                 // 左端元素離開
            left++;
        }
    }
    return best == INT_MAX ? 0 : best;
}
