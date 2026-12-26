class MapSum:
    def __init__(self):
        self.root = {}
        self.vals = {}

    def insert(self, key, val):
        delta = val - self.vals.get(key, 0)       # 同一個 key 重複插入：要用「新值 − 舊值」修正沿途的總和
        self.vals[key] = val
        node = self.root
        for ch in key:
            node = node.setdefault(ch, {"#sum": 0})
            node["#sum"] += delta                 # 每個節點存「走過這裡的所有 key 的值的總和」

    def sum(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:
                return 0
            node = node[ch]
        return node["#sum"]
