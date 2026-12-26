// 逐步演示產生器的測試。需要 Node 22.18+（可直接執行 .ts；較舊版本加 --experimental-strip-types）。
// 執行：node tests/patterns/windowSteps.test.mjs
import assert from 'node:assert/strict';
import { buildSteps, scenarios } from '../../src/lib/patterns/windowSteps.ts';

let seed = 12345;
const rnd = (n) => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff), seed % n);
const subs = (a) => a.flatMap((_, i) => a.slice(i).map((__, j) => a.slice(i, i + j + 1)));
const prod = (t) => t.reduce((x, y) => x * y, 1);
const sum = (t) => t.reduce((x, y) => x + y, 0);

// 暴力解：與 buildSteps 的參數相同（k=4 / 目標 7 / 乘積上限 100）
const brute = {
  fixed: (a, k) => Math.max(...a.map((_, i) => (i + k <= a.length ? sum(a.slice(i, i + k)) : -Infinity))),
  longest: (a) => Math.max(0, ...subs(a).filter((t) => new Set(t).size === t.length).map((t) => t.length)),
  shortest: (a) => {
    const ok = subs(a).filter((t) => sum(t) >= 7).map((t) => t.length);
    return ok.length ? Math.min(...ok) : 0;
  },
  count: (a) => subs(a).filter((t) => prod(t) < 100).length,
};

const PHASES = new Set(['add', 'check', 'update', 'shrink', 'done']);

function checkStructure(mode, items, steps, k) {
  assert.equal(steps.at(-1).phase, 'done', `${mode}: 最後一步必須是 done`);
  assert.equal(steps.filter((s) => s.phase === 'done').length, 1, `${mode}: 只能有一個 done`);
  assert.equal(steps.filter((s) => s.phase === 'add').length, items.length, `${mode}: 每個元素恰好加入一次`);
  steps.forEach((s, i) => {
    assert.ok(PHASES.has(s.phase));
    assert.ok(s.left >= 0 && s.right < items.length, `${mode} step ${i}: 範圍越界`);
    assert.ok(s.left <= s.right + 1, `${mode} step ${i}: left 超過 right+1`);
    assert.ok(s.note.length > 0 && s.state.length > 0 && s.answer.length > 0);
    const next = steps[i + 1];
    if (mode !== 'fixed') {
      if (s.phase === 'add') assert.equal(next.phase, 'check', `${mode}: add 後必須 check`);
      if (s.phase === 'shrink') assert.equal(next.phase, 'check', `${mode}: shrink 後必須 check`);
    }
    const win = items.slice(s.left, s.right + 1);
    if (s.phase === 'update') {
      if (mode === 'fixed') assert.equal(win.length, k, '定長：update 時視窗必須剛好 k 格');
      if (mode === 'longest') assert.equal(new Set(win).size, win.length, '最長：update 時視窗必須合法');
      if (mode === 'shortest') assert.ok(sum(win) >= 7, '最短：update 時視窗必須合法');
      if (mode === 'count') assert.ok(prod(win) < 100, '計數：update 時視窗必須合法');
    }
    if (s.phase === 'shrink') assert.ok(i > 0 && s.left > steps[i - 1].left, `${mode}: shrink 必須讓 left 前進`);
  });
}

// 1) 內建範例的已知答案
const known = { fixed: 51, longest: 3, shortest: 2, count: 8 };
for (const [mode, want] of Object.entries(known)) {
  const sc = scenarios[mode];
  const steps = buildSteps(sc);
  assert.equal(steps.at(-1).value, want, `${mode} 範例答案`);
  assert.equal(brute[mode](sc.items, sc.k), want, `${mode} 暴力解與已知答案一致`);
  checkStructure(mode, sc.items, steps, sc.k);
}

// 2) 隨機測資對照暴力解
for (let t = 0; t < 400; t++) {
  const n = 1 + rnd(8);
  const cases = {
    fixed: { items: Array.from({ length: n }, () => rnd(15) - 5), k: 1 + rnd(n) },
    longest: { items: Array.from({ length: n }, () => 'abcd'[rnd(4)]) },
    shortest: { items: Array.from({ length: n }, () => 1 + rnd(6)) },
    count: { items: Array.from({ length: n }, () => 1 + rnd(9)) },
  };
  for (const [mode, c] of Object.entries(cases)) {
    const sc = { ...scenarios[mode], items: c.items, k: c.k };
    const steps = buildSteps(sc);
    assert.equal(steps.at(-1).value, brute[mode](c.items, c.k), `${mode} ${JSON.stringify(c)}`);
    checkStructure(mode, c.items, steps, c.k);
  }
}
console.log('windowSteps: all tests passed');
