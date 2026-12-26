// 取自 articles/03/01_fixed_length_window.md
class Solution {
public:
    double findMaxAverage(vector<int>& nums, int k) {
        int n = nums.size();
        double sum = 0;

        // 建立 window
        for (int i = 0; i < k; i++) {
            sum += nums[i];  // 移動右指標
        }
        double maxAvg = sum / k;

        for (int i = k; i < n; i++) {
            sum += nums[i];       // 移動右指標
            sum -= nums[i - k];   // 移動左指標
            maxAvg = max(maxAvg, sum / k);
        }

        return maxAvg;
    }
};
