def find_content_children(g, s):
    g, s = sorted(g), sorted(s)
    i = 0
    for x in s:
        if i < len(g) and g[i] <= x:
            i += 1
    return i
