def replace_words(dictionary, sentence):
    root = {}
    for w in dictionary:
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node["#"] = True

    def shortest_root(word):
        node = root
        for i, ch in enumerate(word):
            if ch not in node:
                break
            node = node[ch]
            if "#" in node:                       # 走到第一個「單詞結尾」：這就是最短的詞根
                return word[:i + 1]
        return word

    return " ".join(shortest_root(w) for w in sentence.split())
