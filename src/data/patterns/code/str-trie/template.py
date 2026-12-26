class Trie:
    def __init__(self):
        self.root = {}                            # 每個節點是一個字典：字母 → 子節點

    def insert(self, word):
        node = self.root
        for ch in word:                           # @walk 一個字一個字往下走
            if ch not in node:                    # @create 這條路還沒有，就新建一個節點
                node[ch] = {}                     # @create
            node = node[ch]                       # @walk
        node["#"] = True                          # @end 標記：有一個單詞在這裡結束

    def search(self, word):
        node = self.root
        for ch in word:
            if ch not in node:
                return False
            node = node[ch]
        return "#" in node                        # @done 走到底了，還要確認這裡是單詞的結尾

    def starts_with(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:
                return False
            node = node[ch]
        return True                               # 前綴只要走得到就行，不用結尾標記
