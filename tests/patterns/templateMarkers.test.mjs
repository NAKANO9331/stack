// 模板標記解析的測試。需要 Node 22.18+。
// 執行：node tests/patterns/templateMarkers.test.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { parseTemplate, stripMarkers } from '../../src/lib/patterns/templateMarkers.ts';

const root = new URL('../../src/data/patterns/code/', import.meta.url);
const EXPECTED = {
  'fixed-window': ['add', 'check', 'shrink', 'update'],
  'longest-window': ['add', 'check', 'shrink', 'update'],
  'shortest-window': ['add', 'check', 'shrink', 'update'],
  'count-window': ['add', 'check', 'shrink', 'update'],
  'lower-bound': ['check', 'done', 'left', 'loop', 'mid', 'right'],
  'monotone-judgment': ['check', 'done', 'left', 'loop', 'mid', 'right'],
  'answer-min': ['check', 'done', 'left', 'loop', 'mid', 'right'],
  'answer-max': ['check', 'done', 'left', 'loop', 'mid', 'right'],
  'opposite-sum': ['calc', 'done', 'found', 'left', 'loop', 'right'],
  'opposite-shrink': ['calc', 'done', 'left', 'loop', 'right', 'update'],
  'same-direction': ['check', 'done', 'loop', 'write'],
  'next-greater': ['check', 'done', 'loop', 'pop', 'push', 'record'],
  'rectangle': ['calc', 'check', 'done', 'loop', 'pop', 'push', 'record'],
  'lexicographic': ['check', 'done', 'loop', 'pop', 'push'],
  'monotone-queue': ['check', 'done', 'expire', 'loop', 'pop', 'push', 'record'],
  'prefix-range': ['build', 'loop', 'query'],
  'prefix-hash': ['done', 'loop', 'prefix', 'query', 'store'],
  'difference-array': ['add', 'cancel', 'done', 'loop', 'restore'],
  'top-k': ['check', 'done', 'loop', 'pop', 'push'],
  'greedy-heap': ['check', 'done', 'loop', 'pop', 'push'],
  'sweep-heap': ['check', 'done', 'loop', 'pop', 'push'],
  'uf-count': ['check', 'done', 'find', 'loop', 'union'],
  'uf-group': ['done', 'fill', 'group', 'union'],
  'uf-size': ['check', 'done', 'find', 'loop', 'size', 'union'],
  'dp-linear': ['base', 'done', 'loop', 'transition'],
  'knapsack': ['done', 'init', 'loop', 'update'],
  'seq-dp': ['check', 'done', 'loop', 'match', 'skip'],
  'sort-match': ['assign', 'check', 'done', 'loop'],
  'greedy-interval': ['check', 'done', 'keep', 'loop', 'sort'],
  'greedy-reach': ['check', 'done', 'loop', 'update'],
  'bt-subset': ['choose', 'done', 'loop', 'record', 'recurse', 'undo'],
  'bt-permutation': ['choose', 'done', 'loop', 'record', 'recurse', 'skip', 'undo'],
  'bt-constraint': ['check', 'choose', 'done', 'loop', 'record', 'recurse', 'undo'],
  'grid-dfs': ['check', 'count', 'done', 'loop', 'sink', 'spread'],
  'bfs-shortest': ['done', 'expand', 'loop', 'pop', 'push'],
  'topo-sort': ['build', 'done', 'init', 'loop', 'pop', 'push', 'relax'],
  'dijkstra': ['done', 'loop', 'pop', 'push', 'relax', 'stale'],
  'bellman-ford': ['commit', 'copy', 'done', 'relax', 'round'],
  'floyd': ['done', 'init', 'loop', 'relax'],
  'bit-basic': ['done', 'drop', 'loop'],
  'bit-xor': ['done', 'loop', 'xor'],
  'math-gcd': ['done', 'loop', 'step'],
  'math-sieve': ['check', 'done', 'loop', 'mark'],
  'str-kmp': ['done', 'fallback', 'loop', 'match'],
  'str-palindrome': ['done', 'expand', 'loop', 'record'],
  'str-hash': ['check', 'done', 'loop', 'record', 'repeat'],
  'str-trie': ['create', 'done', 'end', 'walk'],
  'list-pointer': ['advance', 'done', 'flip', 'loop', 'save'],
  'tree-dfs': ['base', 'combine', 'left', 'right'],
  'tree-bfs': ['done', 'level', 'loop', 'push', 'visit'],
};
for (const [id, expected] of Object.entries(EXPECTED)) {
  const src = fs.readFileSync(new URL(`${id}/template.py`, root), 'utf8');

  const all = parseTemplate(src);
  const phases = new Set(all.filter((l) => l.phase).map((l) => l.phase));
  assert.deepEqual([...phases].sort(), expected, `${id}: 標記要齊全，且不能有多餘的`);
  assert.ok(all.every((l) => !l.text.includes('@')), `${id}: 顯示的文字不能還留著標記`);
  assert.equal(all.length, src.replace(/\n$/, '').split('\n').length, `${id}: 沒有 dropDocstring 時行數不變`);

  const body = parseTemplate(src, { dropDocstring: true });
  assert.ok(body.some((l) => /^(def |class )/.test(l.text)), `${id}: 應該有 def`);
  assert.ok(/^(def |class |from |import )/.test(body[0].text), `${id}: 第一行應該是 def 或 import（docstring 要被移除）`);
  assert.ok(body.every((l) => !l.text.includes('"""')), `${id}: docstring 應該被移除`);
  assert.deepEqual(
    body.filter((l) => l.phase).map((l) => l.phase),
    all.filter((l) => l.phase).map((l) => l.phase),
    `${id}: 移除 docstring 不能影響標記`
  );
  assert.ok(!stripMarkers(src).includes('@'), `${id}: stripMarkers 不應留索引記`);

  // 拿掉標記後仍是合法的 Python 語意：縮排與程式碼本身不能被改動
  const orig = src.split('\n').filter((l) => /# @/.test(l));
  const shown = parseTemplate(src).filter((l) => l.phase);
  orig.forEach((o, i) => {
    const code = o.slice(0, o.indexOf('#')).trimEnd();
    assert.ok(shown[i].text.startsWith(code), `${id}: 第 ${i + 1} 個標記行的程式碼被改動：${shown[i].text}`);
  });
}
console.log('templateMarkers: all tests passed');
