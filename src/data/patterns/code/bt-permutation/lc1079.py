from collections import Counter


def num_tile_possibilities(tiles):
    cnt = Counter(tiles)

    def dfs():
        total = 0
        for ch in cnt:
            if cnt[ch] > 0:
                cnt[ch] -= 1                      # 選一張
                total += 1 + dfs()                # 這個序列算一個，再加上它後面能接的所有序列
                cnt[ch] += 1                      # 回溯：放回去
        return total

    return dfs()
