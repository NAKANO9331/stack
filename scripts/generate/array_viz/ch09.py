"""第 9 章：位元運算。"""
from .core import Rec, scenario


def bits(x, width):
    return [str(x >> i & 1) for i in range(width - 1, -1, -1)]


@scenario
def bit_ops(a=0b101101, b=0b011011, width=6):
    cols = [f'2^{i}' for i in range(width - 1, -1, -1)]
    r = Rec('bit-ops', 'AND、OR、XOR：每一位各自運算', '一列是一個數的二進位；每一欄獨立計算，不會互相進位',
            rows=['a', 'b', '結果'], cols=cols)
    ra, rb = bits(a, width), bits(b, width)
    r.snap(f'a = {a}（{"".join(ra)}），b = {b}（{"".join(rb)}）。', [ra, rb, [''] * width])
    results = {}
    for name, op, desc in (('a & b', lambda x, y: x & y, '兩個都是 1 才是 1'),
                           ('a | b', lambda x, y: x | y, '有一個是 1 就是 1'),
                           ('a ^ b', lambda x, y: x ^ y, '不一樣才是 1')):
        v = op(a, b)
        results[name] = v
        rv = bits(v, width)
        r.snap(f'{name} = {v}：{desc}。', [ra, rb, rv], {(2, i): 'hit' for i in range(width) if rv[i] == '1'})
    r.result = results
    return r


@scenario
def kernighan(x=0b10110100, width=8):
    cols = [f'2^{i}' for i in range(width - 1, -1, -1)]
    r = Rec('kernighan', 'x & (x − 1)：每次消掉最低位的 1', '數 1 的個數只要做「1 的個數」次，而不是位數次',
            rows=['x', 'x − 1', 'x & (x−1)'], cols=cols)
    count = 0
    r.snap(f'x = {x}（{"".join(bits(x, width))}）。', [bits(x, width), [''] * width, [''] * width])
    while x:
        y = x - 1
        low = (x & -x).bit_length() - 1
        nxt = x & y
        count += 1
        r.snap(f'x − 1 會把最低位的 1（2^{low}）變成 0，並把它右邊的 0 全部變成 1；兩者 AND 就只消掉那個 1。第 {count} 次。',
               [bits(x, width), bits(y, width), bits(nxt, width)],
               {(0, width - 1 - low): 'cur', (2, width - 1 - low): 'rej'})
        x = nxt
    r.result = {'count': count}
    r.snap(f'x 變成 0，總共 {count} 個 1。', [bits(0, width), [''] * width, [''] * width], {})
    return r
