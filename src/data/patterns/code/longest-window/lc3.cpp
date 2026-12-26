// 取自 articles/03/02_variable_length_window.md
class Solution {
public:
    int lengthOfLongestSubstring(string s) {
        int n = s.size();
        unordered_set<char> window;
        int left = 0, maxLen = 0;

        for (int right = 0; right < n; right++) {
            // 加入右邊字元
            char c = s[right];

            // 收縮視窗：當有重複字元時
            while (window.count(c)) {
                window.erase(s[left]);
                left++;
            }

            // 加入新字元
            window.insert(c);

            // 更新最長長度
            maxLen = max(maxLen, right - left + 1);
        }

        return maxLen;
    }
};
