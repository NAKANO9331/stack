#!/usr/bin/env python3
"""
產生文章內嵌的「圖演算法逐步演示」資料：src/data/articles/graph/<id>.json

每個演算法在這裡真的跑一遍，每個有意義的時刻存一張快照（節點／邊的狀態、標籤、資料結構內容、說明文字）。
前端 GraphViz 只負責播放，不會自己重算，所以畫面上看到的數字一定來自真正執行的結果。
正確性由 tests/articles/test_graph_viz.py 用獨立的參考解對照（見該檔）。

    python3 scripts/generate/gen_graph_viz.py            產生
    python3 scripts/generate/gen_graph_viz.py --check    檢查檔案是否是最新的
"""
import heapq
import json
import os
import sys
from collections import defaultdict, deque

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'data', 'articles', 'graph')
INF = float('inf')


def fmt(x):
    return '∞' if x == INF else str(x)


class Rec:
    """記錄器：維護目前狀態，snap() 存一張完整快照。"""

    def __init__(self, id, title, directed, nodes, edges, hint=''):
        self.id, self.title, self.directed, self.hint = id, title, directed, hint
        self.nodes = nodes  # name -> (x, y)，座標範圍 0..100 × 0..60
        self.edges = edges  # (u, v) 或 (u, v, w)
        self.weighted = bool(edges) and len(edges[0]) == 3
        self.ncls, self.ecls, self.lab, self.elab, self.panels = {}, {}, {}, {}, []
        self.steps = []
        self.result = {}

    def eid(self, u, v):
        for i, e in enumerate(self.edges):
            if (e[0], e[1]) == (u, v) or (not self.directed and (e[1], e[0]) == (u, v)):
                return i
        raise KeyError((u, v))

    def snap(self, text, panels=None):
        self.steps.append({
            't': text,
            'n': dict(self.ncls),
            'e': {str(k): v for k, v in self.ecls.items()},
            'l': dict(self.lab),
            'el': {str(k): v for k, v in self.elab.items()},
            'p': panels if panels is not None else [dict(p) for p in self.panels],
        })

    def dump(self):
        return {
            'id': self.id,
            'title': self.title,
            'directed': self.directed,
            'weighted': self.weighted,
            'hint': self.hint,
            'nodes': [{'id': k, 'x': x, 'y': y} for k, (x, y) in self.nodes.items()],
            'edges': [{'u': e[0], 'v': e[1], **({'w': e[2]} if len(e) == 3 else {})} for e in self.edges],
            'result': self.result,
            'steps': self.steps,
        }


def lst(name, items):
    return {'name': name, 'items': [str(i) for i in items]}


def adjacency(edges, directed):
    adj = defaultdict(list)  # 孤立的點沒有出現在邊裡，查不到時回傳空串列
    for e in edges:
        u, v = e[0], e[1]
        w = e[2] if len(e) == 3 else 1
        adj[u].append((v, w))
        if not directed:
            adj[v].append((u, w))
    for k in adj:
        adj[k].sort()
    return adj


# ───────────────────────── BFS ─────────────────────────
GRID_NODES = {'A': (8, 30), 'B': (28, 10), 'C': (28, 50), 'D': (50, 10), 'E': (50, 50), 'F': (72, 30), 'G': (92, 30)}
GRID_EDGES = [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'E'), ('D', 'F'), ('E', 'F'), ('F', 'G')]


def bfs(nodes=GRID_NODES, edges=GRID_EDGES):
    r = Rec('bfs-order', 'BFS：一層一層往外擴', False, nodes, edges,
            '節點下方的數字是「從 A 走到這裡最少要幾步」')
    adj = adjacency(edges, False)
    start = next(iter(nodes))
    dist, q, order = {start: 0}, deque([start]), []
    r.ncls[start], r.lab[start] = 'seen', '0'
    r.snap(f'起點 {start} 距離 0，放進佇列。', [lst('佇列', q), lst('出隊順序', order)])
    while q:
        u = q.popleft()
        order.append(u)
        r.ncls[u] = 'cur'
        r.snap(f'從佇列前端取出 {u}（距離 {dist[u]}），接著檢查它的每個鄰居。', [lst('佇列', q), lst('出隊順序', order)])
        found = []
        for v, _ in adj[u]:
            e = r.eid(u, v)
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
                r.ncls[v], r.lab[v], r.ecls[e] = 'seen', str(dist[v]), 'tree'
                found.append(v)
            elif e not in r.ecls:
                r.ecls[e] = 'rej'
        r.ncls[u] = 'done'
        txt = f'{u} 的新鄰居：{"、".join(found)}，距離都是 {dist[u] + 1}，依序入佇列。' if found else f'{u} 沒有新的鄰居（相連的點都已經看過）。'
        r.snap(txt, [lst('佇列', q), lst('出隊順序', order)])
    r.result = {'dist': dist, 'order': order}
    r.snap('佇列空了，每個點的距離就是最少步數。', [lst('佇列', q), lst('出隊順序', order)])
    return r


# ───────────────────────── DFS ─────────────────────────
def dfs(nodes=GRID_NODES, edges=GRID_EDGES):
    r = Rec('dfs-order', 'DFS：一路走到底，走不下去再回頭', False, nodes, edges,
            '節點下方是「第幾個被走到」；灰虛線是遇到已在路徑上的點（回邊，代表有環）')
    adj = adjacency(edges, False)
    dfn, path, order_out = {}, [], []
    cyc = []

    def mark():
        for x in path[:-1]:
            r.ncls[x] = 'seen'
        if path:
            r.ncls[path[-1]] = 'cur'

    def go(u, parent):
        dfn[u] = len(dfn) + 1
        path.append(u)
        r.lab[u] = str(dfn[u])
        mark()
        r.snap(f'進入 {u}（第 {dfn[u]} 個到訪）。', [lst('目前路徑（遞迴堆疊）', path)])
        for v, _ in adj[u]:
            e = r.eid(u, v)
            if v == parent or e in r.ecls:
                continue
            if v not in dfn:
                r.ecls[e] = 'tree'
                r.snap(f'{u} 的鄰居 {v} 沒走過，沿著邊 {u}-{v} 往下走。', [lst('目前路徑（遞迴堆疊）', path)])
                go(v, u)
                mark()
            else:
                r.ecls[e] = 'rej'
                cyc.append((u, v))
                r.snap(f'{u} 的鄰居 {v} 已經在目前路徑上，這是一條回邊 → 圖裡有環。', [lst('目前路徑（遞迴堆疊）', path)])
        path.pop()
        order_out.append(u)
        r.ncls[u] = 'done'
        mark()
        r.snap(f'{u} 的鄰居都處理完了，回溯到上一層。', [lst('目前路徑（遞迴堆疊）', path)])

    for s0 in nodes:
        if s0 not in dfn:
            go(s0, None)
    r.result = {'dfn': dfn, 'finish': order_out, 'back_edges': cyc}
    return r


# ───────────────────────── 並查集 ─────────────────────────
UF_NODES = {str(i): (10 + 12 * i, 12 if i % 2 == 0 else 46) for i in range(8)}
UF_EDGES = [('0', '1'), ('2', '3'), ('1', '3'), ('4', '5'), ('6', '7'), ('5', '7'), ('0', '3'), ('3', '5')]


def union_find(nodes=UF_NODES, edges=UF_EDGES):
    r = Rec('union-find', '並查集：把相連的點併成同一組', False, nodes, edges,
            '同顏色 = 同一組；節點下方是它目前的 parent。依序處理每條邊')
    parent = {k: k for k in nodes}
    size = {k: 1 for k in nodes}
    color, ncolor = {}, [0]

    def paint():
        roots = {}
        for k in nodes:
            roots.setdefault(find(k, False), []).append(k)
        for root, members in roots.items():
            if root not in color:
                color[root] = ncolor[0]
                ncolor[0] += 1
        for root, members in roots.items():
            for m in members:
                r.ncls[m] = f'g{color[root] % 6}'
        for k in nodes:
            r.lab[k] = f'p={parent[k]}'

    def find(x, compress=True):
        root = x
        while parent[root] != root:
            root = parent[root]
        if compress:
            while parent[x] != root:
                parent[x], x = root, parent[x]
        return root

    def panels():
        return [lst('parent', [f'{k}→{parent[k]}' for k in nodes]), lst('大小（只看根）', [f'{k}:{size[k]}' for k in nodes if parent[k] == k])]

    paint()
    r.snap('一開始每個點自己一組，parent 都是自己。', panels())
    for u, v in edges:
        e = r.eid(u, v)
        ru, rv = find(u), find(v)
        if ru == rv:
            r.ecls[e] = 'rej'
            paint()
            r.snap(f'邊 {u}-{v}：find({u})={ru}、find({v})={rv}，已經同一組 → 這條邊會形成環，略過。', panels())
        else:
            big, small = (ru, rv) if size[ru] >= size[rv] else (rv, ru)
            parent[small] = big
            size[big] += size[small]
            color[big] = color.get(big, color.get(small))
            r.ecls[e] = 'tree'
            paint()
            r.snap(f'邊 {u}-{v}：根是 {ru} 和 {rv}，不同組 → 小的 {small} 掛到大的 {big} 底下（按大小合併）。', panels())
    groups = {}
    for k in nodes:
        groups.setdefault(find(k), []).append(k)
    redundant = [e for i, e in enumerate(edges) if r.ecls.get(i) == 'rej']
    r.result = {'groups': sorted(sorted(g) for g in groups.values()), 'components': len(groups), 'redundant': redundant}
    r.snap(f'全部處理完，共 {len(groups)} 組。', panels())
    return r


# ───────────────────────── 拓撲排序（Kahn） ─────────────────────────
TOPO_NODES = {'5': (10, 12), '4': (10, 48), '2': (38, 12), '0': (38, 48), '3': (66, 12), '1': (92, 30)}
TOPO_EDGES = [('5', '2'), ('5', '0'), ('4', '0'), ('4', '1'), ('2', '3'), ('3', '1')]


def topo_kahn(nodes=TOPO_NODES, edges=TOPO_EDGES):
    r = Rec('topo-kahn', '拓撲排序（Kahn）：每次拿走沒有前置條件的點', True, nodes, edges,
            '節點下方是「還剩幾個前置條件（入度）」')
    adj = adjacency(edges, True)
    indeg = {k: 0 for k in nodes}
    for u, v in edges:
        indeg[v] += 1
    for k in nodes:
        r.lab[k] = str(indeg[k])
    q = deque(sorted(k for k in nodes if indeg[k] == 0))
    for k in q:
        r.ncls[k] = 'seen'
    order = []
    r.snap(f'算出每個點的入度；入度 0 的點 {"、".join(q)} 先進佇列。', [lst('佇列', q), lst('排序結果', order)])
    while q:
        u = q.popleft()
        order.append(u)
        r.ncls[u] = 'cur'
        r.snap(f'取出 {u} 放進結果。把它「拿走」，它指向的點入度各減 1。', [lst('佇列', q), lst('排序結果', order)])
        notes = []
        for v, _ in adj.get(u, []):
            indeg[v] -= 1
            r.lab[v] = str(indeg[v])
            r.ecls[r.eid(u, v)] = 'tree'
            if indeg[v] == 0:
                q.append(v)
                r.ncls[v] = 'seen'
                notes.append(f'{v} 入度變 0 → 入佇列')
            else:
                notes.append(f'{v} 入度剩 {indeg[v]}')
        r.ncls[u] = 'done'
        r.snap('；'.join(notes) + '。' if notes else f'{u} 沒有指向任何點。', [lst('佇列', q), lst('排序結果', order)])
    r.result = {'order': order, 'has_cycle': len(order) != len(nodes)}
    if r.result['has_cycle']:
        r.snap(f'佇列空了，但只輸出了 {len(order)} 個點，剩下的點入度永遠到不了 0 → 圖裡有環，沒有合法的順序。', [lst('佇列', q), lst('排序結果', order)])
    else:
        r.snap(f'佇列空了，結果包含全部 {len(order)} 個點 → 沒有環，這就是一個合法的順序。', [lst('佇列', q), lst('排序結果', order)])
    return r


# ───────────────────────── Dijkstra ─────────────────────────
DJ_NODES = {'A': (8, 30), 'B': (26, 8), 'C': (40, 28), 'D': (68, 8), 'E': (92, 30), 'F': (62, 53)}
DJ_EDGES = [('A', 'B', 7), ('A', 'C', 9), ('A', 'F', 14), ('B', 'C', 10), ('B', 'D', 15),
            ('C', 'D', 11), ('C', 'F', 2), ('D', 'E', 6), ('E', 'F', 9)]


def dijkstra(nodes=DJ_NODES, edges=DJ_EDGES, directed=False):
    r = Rec('dijkstra', 'Dijkstra：每次確定「目前最近」的那個點', directed, nodes, edges,
            '節點下方是「目前已知從 A 出發的最短距離」')
    adj = adjacency(edges, directed)
    src = next(iter(nodes))
    dist = {k: INF for k in nodes}
    dist[src] = 0
    for k in nodes:
        r.lab[k] = fmt(dist[k])
    heap = [(0, src)]
    final, pred = set(), {}

    def hp():
        return [lst('堆積（距離,點）', [f'({d},{n})' for d, n in sorted(heap)]), lst('已確定', sorted(final))]

    r.snap(f'起點 {src} 距離 0，其他都是 ∞。堆積裡放 (0, {src})。', hp())
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            r.snap(f'取出 ({d},{u})，但 {u} 現在的距離已經是 {dist[u]}，這是過期的紀錄，直接丟掉。', hp())
            continue
        final.add(u)
        r.ecls = {k: v for k, v in r.ecls.items() if v != 'act'}  # 上一輪的「更新」標記先清掉
        r.ncls[u] = 'cur'
        r.snap(f'取出最小的 ({d},{u})：{u} 的距離 {d} 就此確定（邊權都不是負的，不可能再被改短）。', hp())
        notes = []
        for v, w in adj[u]:
            if v in final:
                continue
            e = r.eid(u, v)
            if d + w < dist[v]:
                old = dist[v]
                dist[v] = d + w
                pred[v] = u
                heapq.heappush(heap, (dist[v], v))
                r.lab[v] = fmt(dist[v])
                r.ncls[v] = 'seen'
                r.ecls[e] = 'act'
                notes.append(f'{u}→{v}：{d}+{w}={d + w} < {fmt(old)}，更新')
            else:
                notes.append(f'{u}→{v}：{d}+{w}={d + w} ≥ {fmt(dist[v])}，不更新')
        r.ncls[u] = 'done'
        r.snap('；'.join(notes) + '。' if notes else f'{u} 的鄰居都已確定。', hp())
    # 最後把最短路徑樹標出來
    r.ecls = {}
    for v, u in pred.items():
        r.ecls[r.eid(u, v)] = 'tree'
    r.result = {'dist': dist}
    r.snap('堆積空了。粗線是每個點「最後一次被更新」的來源，連起來就是最短路徑樹。', hp())
    return r


# ───────────────────────── Bellman-Ford ─────────────────────────
BF_NODES = {'S': (8, 30), 'T': (32, 8), 'X': (70, 8), 'Y': (32, 52), 'Z': (70, 52)}
BF_EDGES = [('S', 'T', 6), ('S', 'Y', 7), ('T', 'X', 5), ('T', 'Y', 8), ('T', 'Z', -4),
            ('X', 'T', -2), ('Y', 'X', -3), ('Y', 'Z', 9), ('Z', 'S', 2), ('Z', 'X', 7)]


def bellman_ford(nodes=BF_NODES, edges=BF_EDGES):
    r = Rec('bellman-ford', 'Bellman-Ford：把所有邊反覆鬆弛', True, nodes, edges,
            '每一輪把全部的邊各檢查一次；有「更新」的邊會標成橘色')
    src = next(iter(nodes))
    dist = {k: INF for k in nodes}
    dist[src] = 0
    for k in nodes:
        r.lab[k] = fmt(dist[k])
    r.snap(f'起點 {src} 距離 0，其餘 ∞。接下來每一輪依邊的順序全部鬆弛一遍。', [lst('輪數', [0])])
    rounds = 0
    for rd in range(1, len(nodes)):
        changed, notes = False, []
        r.ecls = {}
        for i, (u, v, w) in enumerate(edges):
            if dist[u] != INF and dist[u] + w < dist[v]:
                notes.append(f'{u}→{v}：{fmt(dist[v])} 改成 {dist[u] + w}')
                dist[v] = dist[u] + w
                r.lab[v] = fmt(dist[v])
                r.ecls[i] = 'act'
                changed = True
        rounds = rd
        if changed:
            r.snap(f'第 {rd} 輪：' + '；'.join(notes) + '。', [lst('輪數', [rd])])
        else:
            r.snap(f'第 {rd} 輪：沒有任何邊能再改短 → 提前結束。', [lst('輪數', [rd])])
            break
    neg = any(dist[u] != INF and dist[u] + w < dist[v] for u, v, w in edges)
    r.result = {'dist': dist, 'negative_cycle': neg, 'rounds': rounds}
    r.snap(f'最多 V−1 = {len(nodes) - 1} 輪就會穩定；再多檢查一輪若還能更新，才代表有負環。這張圖沒有負環。', [lst('輪數', [rounds])])
    return r


# ───────────────────────── Floyd-Warshall ─────────────────────────
FL_NODES = {'A': (15, 12), 'B': (80, 12), 'C': (80, 48), 'D': (15, 48)}
FL_EDGES = [('A', 'B', 3), ('A', 'D', 7), ('B', 'A', 8), ('B', 'C', 2), ('C', 'A', 5), ('C', 'D', 1), ('D', 'A', 2)]


def floyd(nodes=FL_NODES, edges=FL_EDGES):
    r = Rec('floyd', 'Floyd-Warshall：允許經過的「中繼站」一個一個加進來', True, nodes, edges,
            '右邊的表是目前的最短距離；橘色格是這一輪被改短的')
    names = list(nodes)
    d = {(a, b): (0 if a == b else INF) for a in names for b in names}
    for u, v, w in edges:
        d[(u, v)] = w

    def mat(hot=()):
        return {'name': '距離表（列→欄）', 'cols': names,
                'rows': [[fmt(d[(a, b)]) for b in names] for a in names],
                'hot': [[names.index(a), names.index(b)] for a, b in hot]}

    r.snap('初始：只有直接相連的邊，其他是 ∞。', [mat()])
    for k in names:
        hot, notes = [], []
        for a in names:
            for b in names:
                if d[(a, k)] != INF and d[(k, b)] != INF and d[(a, k)] + d[(k, b)] < d[(a, b)]:
                    notes.append(f'{a}→{b}：{fmt(d[(a, b)])} 改成 {d[(a, k)]}+{d[(k, b)]}={d[(a, k)] + d[(k, b)]}')
                    d[(a, b)] = d[(a, k)] + d[(k, b)]
                    hot.append((a, b))
        for n in names:
            r.ncls[n] = 'cur' if n == k else ''
        r.snap(f'允許經過 {k}：' + ('；'.join(notes) if notes else '沒有任何一對能被改短') + '。', [mat(hot)])
    r.ncls = {}
    r.result = {'dist': {a: {b: d[(a, b)] for b in names} for a in names}}
    r.snap('四個點都當過中繼站，表裡就是任兩點間的最短距離。', [mat()])
    return r


# ───────────────────────── Tarjan SCC ─────────────────────────
TJ_NODES = {'A': (8, 30), 'B': (28, 8), 'C': (28, 52), 'D': (52, 30), 'E': (70, 8), 'F': (70, 52), 'G': (92, 16), 'H': (92, 44)}
TJ_EDGES = [('A', 'B'), ('B', 'C'), ('C', 'A'), ('B', 'D'), ('D', 'E'), ('E', 'F'), ('F', 'D'), ('F', 'G'), ('G', 'H'), ('H', 'G')]


def tarjan(nodes=TJ_NODES, edges=TJ_EDGES):
    r = Rec('tarjan-scc', 'Tarjan：用 dfn / low 找強連通分量', True, nodes, edges,
            '節點下方是 dfn/low；同顏色 = 同一個強連通分量')
    adj = adjacency(edges, True)
    dfn, low, stack, on, comps = {}, {}, [], set(), []

    def lab(u):
        r.lab[u] = f'{dfn[u]}/{low[u]}'

    def mark(cur):
        for x in stack:
            r.ncls[x] = 'seen'
        r.ncls[cur] = 'cur'

    def pan():
        return [lst('堆疊', stack), lst('已找到的分量', ['{' + ''.join(c) + '}' for c in comps])]

    def go(u):
        dfn[u] = low[u] = len(dfn) + 1
        stack.append(u)
        on.add(u)
        lab(u)
        mark(u)
        r.snap(f'走到 {u}：dfn=low={dfn[u]}，推進堆疊。', pan())
        for v, _ in adj.get(u, []):
            e = r.eid(u, v)
            if v not in dfn:
                r.ecls[e] = 'tree'
                r.snap(f'{u}→{v}：{v} 還沒走過，往下走。', pan())
                go(v)
                mark(u)
                if low[v] < low[u]:
                    low[u] = low[v]
                    lab(u)
                    r.snap(f'從 {v} 回到 {u}：low[{v}]={low[v]} 更小，{u} 的 low 改成 {low[u]}。', pan())
            elif v in on:
                r.ecls[e] = 'act'
                if dfn[v] < low[u]:
                    low[u] = dfn[v]
                    lab(u)
                    r.snap(f'{u}→{v}：{v} 還在堆疊裡（同一圈），{u} 的 low 改成 dfn[{v}]={dfn[v]}。', pan())
                else:
                    r.snap(f'{u}→{v}：{v} 還在堆疊裡，但不比 low[{u}]={low[u]} 小，不更新。', pan())
            else:
                r.ecls[e] = 'rej'
                r.snap(f'{u}→{v}：{v} 已經屬於別的分量，這條邊走不回來，忽略。', pan())
        if low[u] == dfn[u]:
            comp = []
            while True:
                x = stack.pop()
                on.discard(x)
                comp.append(x)
                if x == u:
                    break
            comp.sort()
            comps.append(comp)
            for x in comp:
                r.ncls[x] = f'g{len(comps) - 1}'
            r.snap(f'low[{u}]=dfn[{u}]={dfn[u]}：{u} 是這一圈的起點，把堆疊彈到 {u} 為止，得到分量 {{{"".join(comp)}}}。', pan())
        else:
            r.snap(f'{u} 的 low={low[u]} < dfn={dfn[u]}，它還能走回更早的點，先不結算，回上一層。', pan())

    for s0 in nodes:
        if s0 not in dfn:
            go(s0)
    r.result = {'components': sorted(sorted(c) for c in comps)}
    r.snap(f'全部處理完，共 {len(comps)} 個強連通分量。', pan())
    return r


# ───────────────────────── 最小生成樹 ─────────────────────────
MST_NODES = {'A': (8, 12), 'B': (38, 8), 'C': (78, 8), 'D': (18, 32), 'E': (58, 30), 'F': (34, 52), 'G': (84, 50)}
MST_EDGES = [('A', 'B', 7), ('A', 'D', 5), ('B', 'C', 8), ('B', 'D', 9), ('B', 'E', 7), ('C', 'E', 5),
             ('D', 'E', 15), ('D', 'F', 6), ('E', 'F', 8), ('E', 'G', 9), ('F', 'G', 11)]


def kruskal(nodes=MST_NODES, edges=MST_EDGES):
    r = Rec('kruskal', 'Kruskal：邊由小到大，不成環才收', False, nodes, edges,
            '粗線是已收進生成樹的邊，虛線是因為會成環而放棄的邊')
    parent = {k: k for k in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    order = sorted(range(len(edges)), key=lambda i: (edges[i][2], edges[i][0], edges[i][1]))
    pend = [f'{edges[i][0]}{edges[i][1]}:{edges[i][2]}' for i in order]
    total, picked = 0, []
    r.snap('先把所有邊依權重由小到大排好。', [lst('排序後的邊', pend), lst('已收', picked)])
    for n, i in enumerate(order):
        u, v, w = edges[i]
        ru, rv = find(u), find(v)
        r.ecls[i] = 'act'
        if ru != rv:
            parent[ru] = rv
            total += w
            picked.append(f'{u}{v}')
            r.ecls[i] = 'tree'
            txt = f'邊 {u}-{v}（{w}）：{u}、{v} 不同組 → 收進來，總權重 {total}。'
        else:
            r.ecls[i] = 'rej'
            txt = f'邊 {u}-{v}（{w}）：{u}、{v} 已經連通，收了會成環 → 放棄。'
        r.snap(txt, [lst('排序後的邊', pend[n + 1:]), lst('已收', picked)])
        if len(picked) == len(nodes) - 1:
            r.snap(f'已經收了 {len(picked)} 條邊（點數 − 1），可以提早結束。', [lst('排序後的邊', pend[n + 1:]), lst('已收', picked)])
            break
    r.result = {'weight': total, 'edges': sorted(picked)}
    return r


def prim(nodes=MST_NODES, edges=MST_EDGES):
    r = Rec('prim', 'Prim：從一個點長出去，每次接最便宜的邊', False, nodes, edges,
            '深色是已在樹裡的點；橘色邊是目前「從樹伸出去」的候選邊')
    adj = adjacency(edges, False)
    intree, total, picked, heap = set(), 0, [], []

    def add(u):
        intree.add(u)
        r.ncls[u] = 'done'
        for v, w in adj[u]:
            if v not in intree:
                heapq.heappush(heap, (w, u, v))

    def frontier():
        for i, (a, b, _) in enumerate(edges):
            if r.ecls.get(i) == 'tree':
                continue
            if (a in intree) != (b in intree):
                r.ecls[i] = 'act'
                r.ncls[b if a in intree else a] = 'seen'

    def pan():
        return [lst('候選邊（權重,起,終）', [f'({w},{a},{b})' for w, a, b in sorted(heap) if b not in intree]), lst('已收', picked)]

    first = next(iter(nodes))
    add(first)
    frontier()
    r.snap(f'從 {first} 開始，把 {first} 的所有邊放進堆積（橘色是候選邊）。', pan())
    while heap and len(intree) < len(nodes):
        w, u, v = heapq.heappop(heap)
        if v in intree:
            continue
        e = r.eid(u, v)
        r.ecls[e] = 'tree'
        total += w
        picked.append(f'{u}{v}')
        add(v)
        frontier()
        r.snap(f'堆積裡最小的有效邊是 {u}-{v}（{w}）→ 收進來，{v} 加入樹，總權重 {total}。', pan())
    r.result = {'weight': total, 'edges': sorted(picked)}
    r.ecls = {k: v for k, v in r.ecls.items() if v == 'tree'}
    r.snap('所有點都在樹裡了。', pan())
    return r


# ───────────────────────── 二分圖匹配 ─────────────────────────
MT_NODES = {'L1': (18, 10), 'L2': (18, 23), 'L3': (18, 37), 'L4': (18, 50), 'R1': (82, 16), 'R2': (82, 30), 'R3': (82, 44)}
MT_EDGES = [('L1', 'R1'), ('L1', 'R2'), ('L2', 'R1'), ('L3', 'R2'), ('L3', 'R3'), ('L4', 'R3')]


def hungarian(nodes=MT_NODES, edges=MT_EDGES):
    r = Rec('hungarian', '匈牙利演算法：找增廣路徑', False, nodes, edges,
            '粗線是目前的配對；每次對一個左邊的點，試著幫它找到伴')
    adj = {}
    for u, v in edges:
        adj.setdefault(u, []).append(v)
    match_r = {}  # R -> L

    def matches():
        return [lst('配對', [f'{l}-{rr}' for rr, l in sorted(match_r.items(), key=lambda x: x[1])])]

    def refresh():
        r.ecls = {}
        for rr, l in match_r.items():
            r.ecls[r.eid(l, rr)] = 'tree'

    r.snap('一開始沒有任何配對。依序替每個左邊的點找伴。', matches())
    for u in sorted({a for a, _ in edges}):
        seen, path = set(), []

        def try_(x):
            for rr in adj.get(x, []):
                if rr in seen:
                    continue
                seen.add(rr)
                path.append((x, rr))
                if rr not in match_r or try_(match_r[rr]):
                    return True
                path.pop()
            return False

        before = dict(match_r)
        ok = try_(u)
        if ok:
            # 還原成「找到的路徑」，先顯示路徑，再顯示翻轉後
            ids = [r.eid(a, b) for a, b in path]
            r.ecls = {}
            for rr, l in before.items():
                r.ecls[r.eid(l, rr)] = 'tree'
            for i in ids:
                r.ecls[i] = 'act'
            r.ncls[u] = 'cur'
            steps = ' → '.join(f'{a}-{b}' for a, b in path)
            r.snap(f'{u} 要找伴。試過的路：{steps}。路的終點是沒人要的右邊點，找到增廣路徑。', matches())
            # 翻轉
            for a, b in path:
                match_r[b] = a
            refresh()
            r.ncls[u] = 'done'
            r.snap(f'沿著路徑把「配對／未配對」的邊對調，配對數 +1（現在 {len(match_r)} 對）。', matches())
        else:
            r.ncls[u] = 'rej'
            r.snap(f'{u} 能試的右邊點都被占住，而且占住的人也都換不到別的伴 → {u} 這輪配不到（沒有增廣路徑）。', matches())
    r.result = {'size': len(match_r), 'pairs': sorted((l, rr) for rr, l in match_r.items())}
    r.snap(f'全部試完，最大匹配是 {len(match_r)} 對。', matches())
    return r


# ───────────────────────── 最大流（Edmonds-Karp） ─────────────────────────
MF_NODES = {'S': (6, 30), 'A': (30, 10), 'B': (30, 50), 'C': (70, 10), 'D': (70, 50), 'T': (94, 30)}
MF_EDGES = [('S', 'A', 10), ('S', 'B', 10), ('A', 'B', 2), ('A', 'C', 4), ('A', 'D', 8),
            ('B', 'D', 9), ('C', 'T', 10), ('D', 'C', 6), ('D', 'T', 10)]


def max_flow(nodes=MF_NODES, edges=MF_EDGES):
    r = Rec('max-flow', '最大流（Edmonds-Karp）：反覆找最短的增廣路徑', True, nodes, edges,
            '邊上的數字是「流量 / 容量」；橘色是這一輪找到的增廣路徑')
    n = list(nodes)
    cap, flow = {}, {}
    for u, v, c in edges:
        cap[(u, v)] = c
        flow[(u, v)] = 0
    nbr = {k: set() for k in n}
    for u, v, c in edges:
        nbr[u].add(v)
        nbr[v].add(u)

    def res(u, v):
        return cap.get((u, v), 0) - flow.get((u, v), 0) + flow.get((v, u), 0)

    def labels():
        for i, (u, v, c) in enumerate(edges):
            r.elab[i] = f'{flow[(u, v)]}/{c}'

    total = 0
    labels()
    r.snap('一開始所有邊的流量都是 0。', [lst('總流量', [0])])
    while True:
        prev, q = {'S': None}, deque(['S'])
        while q and 'T' not in prev:
            u = q.popleft()
            for v in sorted(nbr[u]):
                if v not in prev and res(u, v) > 0:
                    prev[v] = u
                    q.append(v)
        if 'T' not in prev:
            break
        path, x = [], 'T'
        while prev[x] is not None:
            path.append((prev[x], x))
            x = prev[x]
        path.reverse()
        b = min(res(u, v) for u, v in path)
        r.ecls = {}
        for u, v in path:
            r.ecls[r.eid(u, v) if (u, v) in cap else r.eid(v, u)] = 'act'
        r.snap('找到增廣路徑 ' + '→'.join(['S'] + [v for _, v in path]) + f'，瓶頸（路上剩餘容量最小的）是 {b}。', [lst('總流量', [total])])
        for u, v in path:
            back = min(flow.get((v, u), 0), b)  # 先退掉反向的流
            if back:
                flow[(v, u)] -= back
            if b - back:
                flow[(u, v)] = flow.get((u, v), 0) + (b - back)
        total += b
        labels()
        r.snap(f'沿路徑推 {b} 單位流量，總流量變 {total}。', [lst('總流量', [total])])
    r.ecls = {}
    reach = set(prev)
    cut = [(u, v) for u, v, c in edges if u in reach and v not in reach]
    for u, v in cut:
        r.ecls[r.eid(u, v)] = 'rej'
    for k in n:
        r.ncls[k] = 'seen' if k in reach else ''
    r.result = {'flow': total, 'cut': sorted(cut), 'source_side': sorted(reach)}
    r.snap(f'再也找不到增廣路徑。最大流 = {total}。淡藍色是還走得到的點，被虛線切開的邊容量加起來剛好也是 {total}（最大流＝最小割）。', [lst('總流量', [total])])
    return r


# ───────────────────────── 二分圖染色 ─────────────────────────
BP_NODES = {'A': (8, 30), 'B': (30, 8), 'C': (30, 52), 'D': (54, 8), 'E': (54, 52), 'F': (78, 30), 'G': (94, 30)}
BP_EDGES_OK = [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'E'), ('D', 'F'), ('E', 'F'), ('F', 'G')]
BP_EDGES_ODD = [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D'), ('D', 'E'), ('E', 'F'), ('F', 'G'), ('B', 'C')]


def bipartite(nodes=BP_NODES, edges=BP_EDGES_OK, id='bipartite-color', title='黑白染色：判斷二分圖'):
    r = Rec(id, title, False, nodes, edges, '兩種顏色代表分到的兩組；邊的兩端必須不同色')
    adj = adjacency(edges, False)
    color, ok = {}, True
    conflict = None
    for s0 in nodes:
        if s0 in color or not ok:
            continue
        color[s0] = 0
        r.ncls[s0] = 'g0'
        q = deque([s0])
        r.snap(f'從 {s0} 開始，染成第 0 組。', [lst('佇列', q)])
        while q and ok:
            u = q.popleft()
            r.ncls[u] = f'g{color[u]}'
            for v, _ in adj[u]:
                e = r.eid(u, v)
                if v not in color:
                    color[v] = color[u] ^ 1
                    r.ncls[v] = f'g{color[v]}'
                    r.ecls[e] = 'tree'
                    q.append(v)
                    r.snap(f'{u} 的鄰居 {v} 還沒染色，染成和 {u} 相反的第 {color[v]} 組。', [lst('佇列', q)])
                elif color[v] == color[u]:
                    ok = False
                    conflict = (u, v)
                    r.ecls[e] = 'rej'
                    r.ncls[u] = r.ncls[v] = 'rej'
                    r.snap(f'{u} 和 {v} 有邊相連，卻都是第 {color[u]} 組，衝突，這張圖不是二分圖（有奇數長度的環）。', [lst('佇列', q)])
                    break
                elif e not in r.ecls:
                    r.ecls[e] = 'rej'
                    r.snap(f'{u}—{v}：兩端顏色本來就不同，沒問題。', [lst('佇列', q)])
    r.result = {'bipartite': ok, 'color': dict(color) if ok else None}
    if ok:
        r.snap('所有邊的兩端都不同色，是二分圖。', [])
    return r


def bipartite_odd():
    return bipartite(BP_NODES, BP_EDGES_ODD, 'bipartite-odd', '黑白染色：遇到奇環就失敗')


# ───────────────────────── 橋與割點 ─────────────────────────
BR_NODES = {'A': (8, 30), 'B': (26, 8), 'C': (30, 52), 'D': (52, 30), 'E': (72, 8), 'F': (72, 52), 'G': (93, 30)}
BR_EDGES = [('A', 'B'), ('A', 'C'), ('B', 'C'), ('C', 'D'), ('D', 'E'), ('D', 'F'), ('E', 'F'), ('F', 'G')]


def bridges(nodes=BR_NODES, edges=BR_EDGES):
    r = Rec('bridges', '橋與割點：dfn / low', False, nodes, edges,
            '節點下方是 dfn/low；亮色的邊是橋；最後會標出割點')
    adj = adjacency(edges, False)
    dfn, low, path = {}, {}, []
    found, cuts = [], set()

    def lab(u):
        r.lab[u] = f'{dfn[u]}/{low[u]}'

    def mark():
        for x in path[:-1]:
            r.ncls[x] = 'seen'
        if path:
            r.ncls[path[-1]] = 'cur'

    def go(u, via, is_root):
        dfn[u] = low[u] = len(dfn) + 1
        path.append(u)
        lab(u)
        mark()
        r.snap(f'走到 {u}：dfn=low={dfn[u]}。', [lst('目前路徑', path)])
        children = 0
        for v, _ in adj[u]:
            e = r.eid(u, v)
            if e == via:
                continue
            if v not in dfn:
                children += 1
                r.ecls[e] = 'tree'
                go(v, e, False)
                mark()
                low[u] = min(low[u], low[v])
                lab(u)
                if low[v] > dfn[u]:
                    found.append((u, v))
                    r.ecls[e] = 'act'
                    r.snap(f'回到 {u}：low[{v}]={low[v]} > dfn[{u}]={dfn[u]}，{v} 那一側連不回 {u} 之前，{u}—{v} 是橋。', [lst('目前路徑', path)])
                else:
                    r.snap(f'回到 {u}：low[{v}]={low[v]} ≤ dfn[{u}]={dfn[u]}，{u}—{v} 不是橋。', [lst('目前路徑', path)])
                if (not is_root) and low[v] >= dfn[u]:
                    cuts.add(u)
            else:
                if dfn[v] < low[u]:
                    low[u] = dfn[v]
                    lab(u)
                    r.snap(f'{u}—{v}：{v} 已經走過（回邊），{u} 的 low 改成 {dfn[v]}。', [lst('目前路徑', path)])
        if is_root and children >= 2:
            cuts.add(u)
        path.pop()
        r.ncls[u] = 'done'
        mark()

    for s0 in nodes:
        if s0 not in dfn:
            go(s0, None, True)
    r.result = {'bridges': sorted(sorted(b) for b in found), 'cuts': sorted(cuts)}
    for c in cuts:
        r.ncls[c] = 'rej'
    r.snap('完成。亮色的邊是橋：' + '、'.join(f'{a}—{b}' for a, b in found) + '；紅色的點是割點：' + '、'.join(sorted(cuts)) + '。', [])
    return r


# ───────────────────────── 網格：島嶼與多源 BFS ─────────────────────────
ISLAND_GRID = ['11000', '11000', '00100', '00011']
ROT_GRID = ['21101', '11011', '01112']


def grid_graph(grid, keep):
    """把網格轉成圖：keep(ch) 為真的格子是節點，上下左右相鄰的節點之間有邊。座標對應到 0..100 × 0..60。"""
    rows, cols = len(grid), len(grid[0])
    name = lambda r, c: f'{chr(65 + r)}{c + 1}'  # noqa: E731  (A1, A2, …, B1, …)
    dx = 80 / max(cols - 1, 1)
    dy = 44 / max(rows - 1, 1)
    nodes, edges = {}, []
    for r in range(rows):
        for c in range(cols):
            if keep(grid[r][c]):
                nodes[name(r, c)] = (round(10 + c * dx), round(8 + r * dy))
    for r in range(rows):
        for c in range(cols):
            if not keep(grid[r][c]):
                continue
            for dr, dc in ((0, 1), (1, 0)):
                nr, nc = r + dr, c + dc
                if nr < rows and nc < cols and keep(grid[nr][nc]):
                    edges.append((name(r, c), name(nr, nc)))
    return nodes, edges, name


def grid_flood(grid=ISLAND_GRID, id='grid-flood'):
    nodes, edges, name = grid_graph(grid, lambda ch: ch == '1')
    r = Rec(id, '島嶼計數：每發現一座新島，就把它整座走完並染成同一色', False, nodes, edges,
            '只畫出陸地格子；相鄰的陸地之間有邊。字母是列、數字是欄')
    rows, cols = len(grid), len(grid[0])
    seen, count = set(), 0
    r.snap('由上到下、由左到右掃描每個格子，遇到「還沒走過的陸地」就是一座新島。', [lst('島嶼數', [0])])
    for rr in range(rows):
        for cc in range(cols):
            if grid[rr][cc] != '1' or (rr, cc) in seen:
                continue
            cls = f'g{count % 6}'
            count += 1
            seen.add((rr, cc))
            stack, island = [(rr, cc)], []
            r.ncls[name(rr, cc)] = 'cur'
            r.snap(f'在 {name(rr, cc)} 發現新的陸地，島嶼數變成 {count}，從這裡開始走遍整座島。', [lst('島嶼數', [count])])
            while stack:
                x, y = stack.pop()
                island.append(name(x, y))
                r.ncls[name(x, y)] = cls
                for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx_, y + dy_
                    if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == '1' and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        r.ecls[r.eid(name(x, y), name(nx, ny))] = 'tree'
                        stack.append((nx, ny))
            r.snap(f'這座島共 {len(island)} 格（{"、".join(sorted(island))}），都標成同一色，之後掃描到它們就會被略過。', [lst('島嶼數', [count])])
    r.result = {'islands': count}
    r.snap(f'掃描結束，一共 {count} 座島。', [lst('島嶼數', [count])])
    return r


def grid_multibfs(grid=ROT_GRID, id='grid-multibfs'):
    nodes, edges, name = grid_graph(grid, lambda ch: ch != '0')
    r = Rec(id, '多源 BFS：所有爛橘子同時出發，一層就是一分鐘', False, nodes, edges,
            '節點下方是「幾分鐘後會爛」；紅色是起點（爛橘子）')
    rows, cols = len(grid), len(grid[0])
    dist, q = {}, deque()
    for rr in range(rows):
        for cc in range(cols):
            if grid[rr][cc] == '2':
                dist[(rr, cc)] = 0
                q.append((rr, cc))
                r.ncls[name(rr, cc)] = 'rej'
                r.lab[name(rr, cc)] = '0'
    r.snap('一開始就把所有爛橘子（起點）一起放進佇列，距離都是 0。', [lst('佇列', [name(*p) for p in q])])
    minute = 0
    while q:
        for _ in range(len(q)):
            x, y = q.popleft()
            for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx_, y + dy_
                if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == '1' and (nx, ny) not in dist:
                    dist[(nx, ny)] = dist[(x, y)] + 1
                    q.append((nx, ny))
                    r.ncls[name(nx, ny)] = 'seen'
                    r.lab[name(nx, ny)] = str(dist[(nx, ny)])
                    r.ecls[r.eid(name(x, y), name(nx, ny))] = 'tree'
        if q:
            minute += 1
            r.snap(f'第 {minute} 分鐘：這一層的新鮮橘子都被傳染，新的一層放進佇列。', [lst('佇列', [name(*p) for p in q])])
    fresh = [(a, b) for a in range(rows) for b in range(cols) if grid[a][b] == '1']
    ok = all(p in dist for p in fresh)
    total = max([dist[p] for p in fresh], default=0) if ok else -1
    r.result = {'minutes': total, 'dist': {name(*p): d for p, d in dist.items()}}
    r.snap(f'佇列空了。全部爛掉需要 {total} 分鐘（最後一層的距離）。' if ok else '佇列空了，還有橘子到不了，答案是 -1。', [])
    return r


# ───────────────────────── 二元樹：中序走訪與最近共同祖先 ─────────────────────────
def tree_layout(parent_child):
    """parent_child: {節點: (左子, 右子)}，根是第一個鍵。回傳 (nodes 座標, edges)。用中序位置當 x、深度當 y。"""
    root = next(iter(parent_child))
    order, depth = [], {}

    def walk(u, d):
        if u is None:
            return
        left, right = parent_child.get(u, (None, None))
        walk(left, d + 1)
        order.append(u)
        depth[u] = d
        walk(right, d + 1)
    walk(root, 0)
    max_d = max(depth.values()) or 1
    n = len(order)
    nodes = {u: (round(8 + i * 84 / max(n - 1, 1)), round(8 + depth[u] * 44 / max_d)) for i, u in enumerate(order)}
    edges = [(u, c) for u, (l, r) in parent_child.items() for c in (l, r) if c is not None]
    return nodes, edges


BST_SHAPE = {'8': ('3', '10'), '3': ('1', '6'), '6': ('4', '7'), '10': (None, '14'), '14': ('13', None)}


def bst_inorder(shape=BST_SHAPE):
    nodes, edges = tree_layout(shape)
    r = Rec('bst-inorder', '二元搜尋樹的中序走訪：結果一定遞增', False, nodes, edges,
            '左子樹 → 自己 → 右子樹；節點下方是第幾個被輸出')
    out, stack = [], []
    root = next(iter(shape))

    def path_cls():
        for x in stack:
            if r.ncls.get(x) != 'done':
                r.ncls[x] = 'seen'

    def go(u):
        if u is None:
            return
        left, right = shape.get(u, (None, None))
        stack.append(u)
        path_cls()
        r.ncls[u] = 'cur'
        r.snap(f'到 {u}：先走完它的左子樹' + ('。' if left else '（沒有左子樹）。'), [lst('目前路徑', stack), lst('輸出', out)])
        go(left)
        out.append(u)
        r.ncls[u] = 'done'
        r.lab[u] = str(len(out))
        r.snap(f'{u} 的左子樹處理完了，輸出 {u}，接著處理右子樹。', [lst('目前路徑', stack), lst('輸出', out)])
        go(right)
        stack.pop()
    go(root)
    r.result = {'order': out}
    for x in out:
        r.ncls[x] = 'done'
    r.snap(f'中序結果 {", ".join(out)}：因為左邊都比較小、右邊都比較大，所以一定由小到大。', [lst('輸出', out)])
    return r


LCA_SHAPE = {'3': ('5', '1'), '5': ('6', '2'), '2': ('7', '4'), '1': ('0', '8')}


def tree_lca(shape=LCA_SHAPE, p='7', q='4', id='tree-lca'):
    nodes, edges = tree_layout(shape)
    r = Rec(id, f'最近共同祖先：{p} 和 {q}', False, nodes, edges,
            '每個節點回傳「子樹裡找到 p 或 q 的話，回傳那個節點」；左右都找到的就是答案')
    root = next(iter(shape))
    ret = {}

    def go(u):
        if u is None:
            return None
        left, right = shape.get(u, (None, None))
        r.ncls[u] = 'cur'
        if u in (p, q):
            ret[u] = u
            r.ncls[u] = 'g1'
            r.lab[u] = f'→{u}'
            r.snap(f'{u} 就是要找的節點之一，直接回傳 {u}（就算 p、q 都在它底下，它也是答案）。', [])
            return u
        r.snap(f'到 {u}：分別到左右子樹找。', [])
        a, b = go(left), go(right)
        if a and b:
            res = u
            r.ncls[u] = 'g2'
            r.lab[u] = f'→{u}'
            r.snap(f'{u} 的左子樹回傳 {a}、右子樹回傳 {b}：p、q 分在兩邊，{u} 就是最近共同祖先。', [])
        else:
            res = a or b
            r.ncls[u] = 'done' if res is None else 'seen'
            r.lab[u] = f'→{res}' if res else '→∅'
            r.snap(f'{u} 只有一邊找到（或都沒找到），把 {res or "空"} 往上傳。', [])
        ret[u] = res
        return res
    ans = go(root)
    r.result = {'lca': ans}
    r.ncls[ans] = 'g2'
    r.snap(f'根回傳 {ans}：{p} 和 {q} 的最近共同祖先是 {ans}。', [])
    return r


GENERATORS = [bfs, dfs, union_find, topo_kahn, dijkstra, bellman_ford, floyd, tarjan, kruskal, prim, hungarian, max_flow,
              bipartite, bipartite_odd, bridges, grid_flood, grid_multibfs, bst_inorder, tree_lca]


def build():
    return {g().id: g().dump() for g in GENERATORS}


def render(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'


def main():
    data = build()
    check = '--check' in sys.argv
    bad = False
    os.makedirs(OUT, exist_ok=True)
    for id, d in data.items():
        path = os.path.join(OUT, id + '.json')
        text = render(d)
        if check:
            cur = open(path, encoding='utf8').read() if os.path.exists(path) else ''
            if cur != text:
                print(f'✗ {id}.json 不是最新的，請執行：python3 scripts/generate/gen_graph_viz.py')
                bad = True
        else:
            open(path, 'w', encoding='utf8').write(text)
    if check:
        if bad:
            sys.exit(1)
        print(f'✓ {len(data)} 個圖演示資料是最新的')
    else:
        print(f'已產生 {len(data)} 個圖演示資料到 {os.path.relpath(OUT)}')


if __name__ == '__main__':
    main()
