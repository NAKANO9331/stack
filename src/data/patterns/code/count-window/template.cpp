// 不定長視窗，數子陣列個數：固定右端點，數有幾個合法的左端點。
// Window 需要提供：add(x)、remove(x)、valid()
// 前提：合法的視窗縮小後仍然合法（條件有單調性）。
template <class Window>
long long countWindow(const vector<int>& items, Window& window) {
    int left = 0;
    long long total = 0;
    for (int right = 0; right < (int)items.size(); right++) {
        window.add(items[right]);               // 右端元素進視窗
        while (!window.valid()) {               // 不合法就一直縮
            window.remove(items[left]);         // 左端元素離開
            left++;
        }
        total += right - left + 1;              // 以 right 結尾的合法子陣列有 right-left+1 個
    }
    return total;
}
