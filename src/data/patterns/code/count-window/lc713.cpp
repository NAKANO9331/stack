// 取自 articles/03/02_variable_length_window.md
class Solution {
public:
    int numSubarrayProductLessThanK(vector<int>& nums, int k) {
        if (k <= 1) return 0;

        int n = nums.size();
        int left = 0, count = 0;
        int product = 1;

        for (int right = 0; right < n; right++) {
            // 加入右邊元素
            product *= nums[right];

            // 收縮視窗：當乘積 >= k
            while (product >= k) {
                product /= nums[left];
                left++;
            }

            // 以 right 結尾的子陣列數量
            count += right - left + 1;
        }

        return count;
    }
};
