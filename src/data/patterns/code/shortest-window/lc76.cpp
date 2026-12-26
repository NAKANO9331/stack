// 取自 articles/03/02_variable_length_window.md
class Solution {
public:
    string minWindow(string s, string t) {
        if (s.empty() || t.empty()) return "";

        // 目標字元計數
        unordered_map<char, int> target;
        for (char c : t) {
            target[c]++;
        }

        // 視窗字元計數
        unordered_map<char, int> window;
        int left = 0, minLen = INT_MAX, start = 0;
        int matched = 0;  // 已匹配的字元種類數

        for (int right = 0; right < s.size(); right++) {
            char c = s[right];

            // 加入右邊字元
            if (target.count(c)) {
                window[c]++;
                if (window[c] == target[c]) {
                    matched++;
                }
            }

            // 收縮視窗：當包含所有字元
            while (matched == target.size()) {
                // 更新最短長度
                if (right - left + 1 < minLen) {
                    minLen = right - left + 1;
                    start = left;
                }

                // 移除左邊字元
                char d = s[left];
                if (target.count(d)) {
                    if (window[d] == target[d]) {
                        matched--;
                    }
                    window[d]--;
                }
                left++;
            }
        }

        return minLen == INT_MAX ? "" : s.substr(start, minLen);
    }
};
