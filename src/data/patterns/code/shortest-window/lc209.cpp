// 取自 articles/03/02_variable_length_window.md
class Solution {
public:
    int minSubArrayLen(int target, vector<int>& nums) {
        int n = nums.size();
        int left = 0, minLen = INT_MAX;
        int sum = 0;

        for (int right = 0; right < n; right++) {
            // 加入右邊元素
            sum += nums[right];

            // 收縮視窗：當和 >= target
            while (sum >= target) {
                // 更新最短長度
                minLen = min(minLen, right - left + 1);

                // 移除左邊元素
                sum -= nums[left];
                left++;
            }
        }

        return minLen == INT_MAX ? 0 : minLen;
    }
};
