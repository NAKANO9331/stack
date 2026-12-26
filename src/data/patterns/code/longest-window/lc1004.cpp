// 取自 articles/03/02_variable_length_window.md
class Solution {
public:
    int longestOnes(vector<int>& nums, int k) {
        int n = nums.size();
        int left = 0, maxLen = 0;
        int zeros = 0;  // 視窗內 0 的數量

        for (int right = 0; right < n; right++) {
            // 加入右邊元素
            if (nums[right] == 0) {
                zeros++;
            }

            // 收縮視窗：當 0 的數量 > k
            while (zeros > k) {
                if (nums[left] == 0) {
                    zeros--;
                }
                left++;
            }

            // 更新最長長度
            maxLen = max(maxLen, right - left + 1);
        }

        return maxLen;
    }
};
