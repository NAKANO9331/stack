#!/usr/bin/env python3
"""
產生文章內嵌的「陣列／表格演算法逐步演示」資料：src/data/articles/array/<id>.json

和 gen_graph_viz.py 一樣：演算法在這裡真的跑一遍，每個有意義的時刻存一張快照（格子內容、
格子狀態、指標位置、資料結構面板、說明文字）。前端 ArrayViz 只負責播放。
正確性由 tests/articles/test_array_viz.py 用獨立的參考解對照。

    python3 scripts/generate/gen_array_viz.py            產生
    python3 scripts/generate/gen_array_viz.py --check    檢查檔案是否是最新的
"""
import json
import os
import sys

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'data', 'articles', 'array')
# 各章的演示放在 array_viz/ 底下，依章節分檔；匯入時就會登記到 SCENARIOS。
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import array_viz  # noqa: E402,F401  （匯入時各章會登記演示）
from array_viz.core import SCENARIOS  # noqa: E402


def build():
    out = {}
    for fn in SCENARIOS:
        r = fn()
        assert r.id not in out, f'重複的演示 id：{r.id}'
        out[r.id] = r.dump()
    return out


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
                print(f'✗ {id}.json 不是最新的，請執行：python3 scripts/generate/gen_array_viz.py')
                bad = True
        else:
            with open(path, 'w', encoding='utf8') as f:
                f.write(text)
    # index.ts 也由這裡產生，新增演示時不用手動登記
    index = render_index(sorted(data))
    index_path = os.path.join(OUT, 'index.ts')
    if check:
        cur = open(index_path, encoding='utf8').read() if os.path.exists(index_path) else ''
        if cur != index:
            print('✗ index.ts 不是最新的，請執行：python3 scripts/generate/gen_array_viz.py')
            bad = True
    else:
        with open(index_path, 'w', encoding='utf8') as f:
            f.write(index)
    if check:
        if bad:
            sys.exit(1)
        print(f'✓ {len(data)} 個陣列演示資料是最新的')
    else:
        print(f'已產生 {len(data)} 個陣列演示資料到 {os.path.relpath(OUT)}')


def render_index(ids):
    def var(i):
        parts = i.split('-')
        return parts[0] + ''.join(p.capitalize() for p in parts[1:])
    lines = ["// 由 scripts/generate/gen_array_viz.py 產生，不要手改。", "import type { ArrayScenario } from './types';"]
    lines += [f"import {var(i)} from './{i}.json';" for i in ids]
    lines += ['', 'export const arrayScenarios: Record<string, ArrayScenario> = {']
    lines += [f"  '{i}': {var(i)} as unknown as ArrayScenario," for i in ids]
    lines += ['};', '']
    return '\n'.join(lines)


if __name__ == '__main__':
    main()
