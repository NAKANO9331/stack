// 定長視窗：視窗長度固定為 k，每次整體右移一格。
// Window 需要提供：add(x)、remove(x)、value()
template <class Window>
int fixedWindow(const vector<int>& items, int k, Window& window) {
    bool has = false;
    int ans = 0;
    for (int right = 0; right < (int)items.size(); right++) {
        window.add(items[right]);               // 右端元素進視窗
        int left = right - k + 1;
        if (left < 0) continue;                 // 視窗還沒長到 k，先繼續填
        int v = window.value();                 // 視窗剛好 k 格，更新答案
        ans = has ? max(ans, v) : v;
        has = true;
        window.remove(items[left]);             // 左端元素離開，準備下一輪
    }
    return ans;
}
