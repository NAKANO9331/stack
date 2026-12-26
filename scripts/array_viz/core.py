"""陣列演示的共用工具：記錄器、登記函式。各章模組 from .core import ... 使用。"""

SCENARIOS = []


def scenario(fn):
    """登記一個演示產生函式（預設參數就是文章裡用的資料）。"""
    SCENARIOS.append(fn)
    return fn


class Rec:
    def __init__(self, id, title, hint='', rows=None, cols=None):
        self.id, self.title, self.hint = id, title, hint
        self.row_labels, self.col_labels = rows, cols
        self.steps, self.result = [], {}

    def snap(self, text, cells, cls=None, ptr=None, panels=None):
        """cells：一維串列或二維串列；cls：{(r, c) 或 c: 狀態}；ptr：{名稱: (r, c) 或 c}。"""
        grid = [cells] if cells and not isinstance(cells[0], (list, tuple)) else cells
        grid = [['' if v is None else str(v) for v in row] for row in grid]

        def key(k):
            return f'{k[0]},{k[1]}' if isinstance(k, tuple) else f'0,{k}'

        def pos(v):
            return (v[0], v[1]) if isinstance(v, tuple) else (0, v)

        pointers = []
        for name, v in (ptr or {}).items():
            if v is None:
                continue
            r, c = pos(v)
            if 0 <= r < len(grid) and 0 <= c < len(grid[r]):
                pointers.append({'name': name, 'r': r, 'c': c})
        self.steps.append({
            't': text,
            'cells': grid,
            'c': {key(k): v for k, v in (cls or {}).items() if v},
            'ptr': pointers,
            'p': panels or [],
        })

    def dump(self):
        return {'id': self.id, 'title': self.title, 'hint': self.hint, 'rowLabels': self.row_labels,
                'colLabels': self.col_labels, 'result': self.result, 'steps': self.steps}


def lst(name, items):
    return {'name': name, 'items': [str(i) for i in items]}


def idx(n):
    return [str(i) for i in range(n)]


