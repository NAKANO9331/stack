// 二分搜尋演示步驟的測試。需要 Node 22.18+。
// 執行：node tests/patterns/searchSteps.test.mjs
import assert from 'node:assert/strict';
import { buildSteps, scenarios } from '../../src/lib/patterns/searchSteps.ts';

const ids = Object.keys(scenarios);
assert.deepEqual(ids.sort(), ['answer-max', 'answer-min', 'lower', 'monotone']);

for (const id of ids) {
  const s = scenarios[id];
  const steps = buildSteps(s);
  const n = s.cells.length;
  const lo0 = s.base;
  const hi0 = s.base + n;

  // 判斷必須先 false 後 true，且最後一格（哨兵之前）的行為能由暴力解算出答案
  let brute = hi0;
  for (let v = lo0; v < hi0; v++) if (s.probe(v).ok) { brute = v; break; }
  for (let v = lo0; v < hi0; v++)
    if (s.probe(v).ok) for (let w = v; w < hi0; w++) assert.ok(s.probe(w).ok, `${id}: 判斷在 ${w} 回到 false，不是單調`);

  const last = steps[steps.length - 1];
  assert.equal(last.phase, 'done', `${id}: 最後一步要是 done`);
  assert.equal(last.value, brute, `${id}: 答案要等於暴力解`);
  assert.equal(steps.filter((x) => x.phase === 'done').length, 1, `${id}: done 只能一次`);

  // 每一步的不變量
  let prev = null;
  for (const st of steps) {
    assert.ok(st.lo >= lo0 && st.hi <= hi0 && st.lo <= st.hi, `${id}: lo/hi 超出範圍 ${JSON.stringify(st)}`);
    // 答案永遠在 [lo, hi]
    assert.ok(brute >= st.lo && brute <= st.hi, `${id}: 答案掉出範圍 ${JSON.stringify(st)}`);
    if (st.mid !== null) assert.ok(st.mid >= st.lo - (st.phase === 'left' ? 1 : 0) && st.mid <= st.hi, `${id}: mid 不合理`);
    if (st.phase === 'check') assert.equal(st.ok, s.probe(st.mid).ok, `${id}: check 的結果不對`);
    if (st.phase === 'right') assert.ok(st.hi === st.mid && st.ok === true, `${id}: right 要把 hi 設成 mid`);
    if (st.phase === 'left') assert.ok(st.lo === st.mid + 1 && st.ok === false, `${id}: left 要把 lo 設成 mid+1`);
    // 範圍只會縮小
    if (prev) assert.ok(st.lo >= prev.lo && st.hi <= prev.hi, `${id}: 範圍變大了`);
    prev = st;
  }

  // 步驟順序：loop → mid → check → right|left，重複，最後 loop → done
  const seq = steps.map((x) => x.phase);
  let i = 0;
  while (i < seq.length - 2) {
    assert.deepEqual(seq.slice(i, i + 3), ['loop', 'mid', 'check'], `${id}: 步驟順序錯誤 @${i}`);
    assert.ok(seq[i + 3] === 'right' || seq[i + 3] === 'left', `${id}: check 後要接 right 或 left`);
    i += 4;
  }
  assert.deepEqual(seq.slice(-2), ['loop', 'done']);

  // 次數：每輪至少丟掉一半（向下取整），迴圈次數 ≤ ceil(log2(n+1))
  const rounds = steps.filter((x) => x.phase === 'check').length;
  assert.ok(rounds <= Math.ceil(Math.log2(n + 1)), `${id}: 迴圈次數 ${rounds} 超過 log2(n+1)`);
  assert.ok(steps.length <= 30, `${id}: 步驟太多，演示會很長`);

  assert.ok(s.answer(brute).length > 0);
}

// 已知答案
assert.equal(buildSteps(scenarios.lower).at(-1).value, 2);
assert.equal(buildSteps(scenarios.monotone).at(-1).value, 4);
assert.equal(buildSteps(scenarios['answer-min']).at(-1).value, 4);
assert.equal(buildSteps(scenarios['answer-max']).at(-1).value, 6);

// 隨機單調判斷：任意 n、任意切點都要找對
for (let n = 1; n <= 40; n++)
  for (let cut = 0; cut <= n; cut++) {
    const sc = {
      ...scenarios.lower,
      cells: Array.from({ length: n }, (_, k) => k),
      base: 0,
      probe: (v) => ({ ok: v >= cut, text: '' }),
    };
    assert.equal(buildSteps(sc).at(-1).value, cut, `n=${n} cut=${cut}`);
  }

console.log('searchSteps: all tests passed');
