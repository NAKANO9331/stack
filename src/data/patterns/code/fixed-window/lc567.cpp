// 取自 articles/03/01_fixed_length_window.md
class Solution {
public:
    bool checkInclusion(string s1, string s2) {
        int n1 = s1.size(), n2 = s2.size();
        if (n1 > n2) return false;

        // 目標字元計數
        vector<int> target(26, 0);
        for (char c : s1) {
            target[c - 'a']++;
        }

        // 建立 window
        vector<int> window(26, 0);
        for (int i = 0; i < n1; i++) {
            window[s2[i] - 'a']++;  // 移動右指標
        }
        if (window == target) return true;

        for (int i = n1; i < n2; i++) {
            window[s2[i] - 'a']++;           // 移動右指標
            window[s2[i - n1] - 'a']--;      // 移動左指標
            if (window == target) {
                return true;
            }
        }

        return false;
    }
};
