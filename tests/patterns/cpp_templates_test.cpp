// C++ 模板的正確性測試：隨機小測資對照暴力解。
// 執行：g++ -std=c++17 -O1 tests/patterns/cpp_templates_test.cpp -o /tmp/cpp_templates_test && /tmp/cpp_templates_test
#include <bits/stdc++.h>
using namespace std;

#include "../../src/data/patterns/code/fixed-window/template.cpp"
#include "../../src/data/patterns/code/longest-window/template.cpp"
#include "../../src/data/patterns/code/shortest-window/template.cpp"
#include "../../src/data/patterns/code/count-window/template.cpp"

struct SumWindow {
    int total = 0;
    void add(int x) { total += x; }
    void remove(int x) { total -= x; }
    int value() const { return total; }
};
struct LimitWindow : SumWindow {  // 合法 = 和不超過 limit
    int limit;
    explicit LimitWindow(int l) : limit(l) {}
    bool valid() const { return total <= limit; }
};
struct AtLeastWindow : SumWindow {  // 合法 = 和至少 target
    int target;
    explicit AtLeastWindow(int t) : target(t) {}
    bool valid() const { return total >= target; }
};

static mt19937 rng(7);
static int rnd(int lo, int hi) { return uniform_int_distribution<int>(lo, hi)(rng); }

int main() {
    for (int t = 0; t < 2000; t++) {
        int n = rnd(1, 9);
        vector<int> a(n), b(n);
        for (int& x : a) x = rnd(-5, 9);   // 定長可含負數
        for (int& x : b) x = rnd(0, 6);    // 不定長要求非負（單調性）
        // 定長
        int k = rnd(1, n), wantFixed = INT_MIN;
        for (int i = 0; i + k <= n; i++) wantFixed = max(wantFixed, accumulate(a.begin() + i, a.begin() + i + k, 0));
        SumWindow sw;
        assert(fixedWindow(a, k, sw) == wantFixed);
        // 最長 / 計數 / 最短（暴力）
        int limit = rnd(0, 12), target = rnd(1, 14);
        int wantLongest = 0, wantShortest = INT_MAX;
        long long wantCount = 0;
        for (int i = 0; i < n; i++) {
            int s = 0;
            for (int j = i; j < n; j++) {
                s += b[j];
                if (s <= limit) { wantLongest = max(wantLongest, j - i + 1); wantCount++; }
                if (s >= target) wantShortest = min(wantShortest, j - i + 1);
            }
        }
        if (wantShortest == INT_MAX) wantShortest = 0;
        LimitWindow lw1(limit), lw2(limit);
        AtLeastWindow aw(target);
        assert(longestWindow(b, lw1) == wantLongest);
        assert(countWindow(b, lw2) == wantCount);
        assert(shortestWindow(b, aw) == wantShortest);
    }
    puts("cpp templates: all tests passed");
    return 0;
}
