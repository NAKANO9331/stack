#!/usr/bin/env node
/**
 * 學習模組的完整測試（npm run test:patterns）。
 * 跨平台：自動找 python3 或 python（Windows 通常只有 python），並強制 UTF-8 輸出，
 * 避免 Windows 中文主控台（cp950／GBK）印不出「✓」而中斷。
 */
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const env = { ...process.env, PYTHONIOENCODING: 'utf-8', PYTHONUTF8: '1' };

const python = ['python3', 'python', 'py'].find((cmd) => {
  const r = spawnSync(cmd, ['--version'], { env, encoding: 'utf8' });
  return r.status === 0 && /Python 3/.test(r.stdout + r.stderr);
});
if (!python) {
  console.error('找不到 Python 3，請先安裝（python3 或 python 指令）。');
  process.exit(1);
}

const pyTests = fs
  .readdirSync(path.join(root, 'tests', 'patterns'))
  .filter((f) => /^test_.+\.py$/.test(f) && f !== 'test_traces.py')
  .sort()
  .map((f) => [python, path.join('tests', 'patterns', f)]);

const steps = [
  ['node', 'scripts/check/validate-patterns.js'],
  ['node', 'scripts/generate/gen-pattern-nav.js', '--check'],
  ...pyTests,
  [python, 'scripts/generate/gen_traces.py', '--check'],
  [python, 'tests/patterns/test_traces.py'],
  ['node', 'tests/patterns/windowSteps.test.mjs'],
  ['node', 'tests/patterns/searchSteps.test.mjs'],
  ['node', 'tests/patterns/templateMarkers.test.mjs'],
  // 文章：圖演算法演示資料與文章內的程式碼
  [python, 'scripts/generate/gen_graph_viz.py', '--check'],
  [python, 'tests/articles/test_graph_viz.py'],
  [python, 'tests/articles/test_graph_articles.py'],
  [python, 'tests/articles/test_grid_articles.py'],
  [python, 'scripts/generate/gen_array_viz.py', '--check'],
  [python, 'tests/articles/test_array_viz.py'],
  // 各章文章的程式碼（tests/articles/test_chNN_articles.py，自動收集）
  ...fs
    .readdirSync(path.join(root, 'tests', 'articles'))
    .filter((f) => /^test_ch\d\d_articles\.py$/.test(f))
    .sort()
    .map((f) => [python, path.join('tests', 'articles', f)]),
];

for (const [cmd, ...args] of steps) {
  const label = [path.basename(cmd), ...args].join(' ');
  const r = spawnSync(cmd, args, { cwd: root, env, stdio: 'inherit' });
  if (r.status !== 0) {
    console.error(`\n✗ 失敗：${label}`);
    process.exit(r.status ?? 1);
  }
}
console.log(`\n✓ 學習模組 ${steps.length} 項測試全部通過（Python：${python}）`);
