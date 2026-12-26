from collections import Counter


def largest_component_size(nums):
    top = max(nums) + 1
    parent = list(range(top))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for x in nums:
        d = 2
        y = x
        while d * d <= y:                         # 把每個數和它的質因數併成一組
            if y % d == 0:
                parent[find(x)] = find(d)
                while y % d == 0:
                    y //= d
            d += 1
        if y > 1:
            parent[find(x)] = find(y)
    cnt = Counter(find(x) for x in nums)          # 統計每一組裡有幾個 nums 的數
    return max(cnt.values())
