"""第 1 章：資料結構入門（動態陣列擴容、雜湊表的分離鏈結）。"""
from .core import Rec, lst, scenario


@scenario
def dynamic_array(pushes=(7, 3, 9, 4, 1, 8, 6, 2, 5)):
    cap_max = 1
    while cap_max < len(pushes):
        cap_max *= 2
    r = Rec('dynamic-array', '動態陣列：容量滿了就加倍', '灰框是已配置但還沒用的容量；加倍時要把舊資料全部複製過去',
            cols=[str(i) for i in range(cap_max)])
    data, cap, copies = [], 1, 0

    def cells():
        return [str(x) for x in data] + ['·'] * (cap - len(data)) + [''] * (cap_max - cap)

    def cls(extra=None):
        c = {i: 'rej' for i in range(cap, cap_max)}
        c.update({i: 'win' for i in range(len(data))})
        c.update(extra or {})
        return c
    r.snap('一開始容量 1，還沒有資料。', cells(), cls(), {}, [lst('容量', [cap]), lst('累計複製次數', [copies])])
    for x in pushes:
        if len(data) == cap:
            copies += len(data)
            cap *= 2
            r.snap(f'要放 {x}，但容量 {cap // 2} 已經滿了：配置一塊容量 {cap} 的新空間，把 {len(data)} 個舊元素複製過去。', cells(),
                   cls({i: 'g2' for i in range(len(data))}), {}, [lst('容量', [cap]), lst('累計複製次數', [copies])])
        data.append(x)
        r.snap(f'把 {x} 放在索引 {len(data) - 1}，O(1)。', cells(), cls({len(data) - 1: 'cur'}), {'新': len(data) - 1},
               [lst('容量', [cap]), lst('累計複製次數', [copies])])
    r.result = {'capacity': cap, 'copies': copies}
    r.snap(f'放了 {len(pushes)} 個元素，總共只複製了 {copies} 次（< 2n），所以每次 append 的均攤成本是 O(1)。', cells(), cls(), {},
           [lst('容量', [cap]), lst('累計複製次數', [copies])])
    return r


@scenario
def hash_chaining(keys=(15, 22, 8, 33, 4, 26, 11, 40), buckets=7):
    width = max(4, max(sum(1 for k in keys if k % buckets == b) for b in range(buckets)))
    r = Rec('hash-chaining', '雜湊表：分離鏈結法', f'key 放進第 key % {buckets} 個桶子；同一桶的 key 串成一條鏈',
            rows=[f'桶 {b}' for b in range(buckets)], cols=[f'第{i + 1}個' for i in range(width)])
    table = [[] for _ in range(buckets)]

    def grid():
        return [[str(x) for x in row] + [''] * (width - len(row)) for row in table]
    r.snap(f'一開始 {buckets} 個空桶。', grid(), {})
    for k in keys:
        b = k % buckets
        table[b].append(k)
        collide = len(table[b]) > 1
        msg = f'{k} % {buckets} = {b}，放進桶 {b}' + ('（和已經在裡面的 key 碰撞，接在鏈的後面）。' if collide else '。')
        r.snap(msg, grid(), {(b, len(table[b]) - 1): 'cur'} | {(b, i): 'win' for i in range(len(table[b]) - 1)})
    target = keys[min(3, len(keys) - 1)]
    b = target % buckets
    pos = table[b].index(target)
    r.result = {'table': table}
    r.snap(f'查詢 {target}：只要算 {target} % {buckets} = {b}，在桶 {b} 的鏈上比對 {pos + 1} 次就找到。鏈越短越快，所以要控制負載因子。',
           grid(), {(b, i): 'win' for i in range(pos)} | {(b, pos): 'hit'})
    return r
