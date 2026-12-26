#!/usr/bin/env node
/**
 * 技巧課程的冒煙測試：對「已經跑起來」的網站逐頁檢查。
 *
 *   npm run dev            （或 npm run build && npm start）
 *   node scripts/smoke-patterns.mjs [網址，預設 http://localhost:3000]
 *
 * 檢查：路線總覽、題型辨識器、每個主題頁與每一課都回 200；頁面有必備的區塊（關鍵卡、題單、路線圖、本課目錄…）；題單題數與資料相符；
 * 有演示的課有演示區；沒有 undefined / NaN / [object Object] 漏出來；站內文章連結可開；未知的課回 404。
 * 這只能檢查「伺服器端產生的 HTML」；點擊與動畫要靠 docs/pattern-lessons-testing.md 的手動清單。
 * 需要 Node 18 以上（內建 fetch）。
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIR = path.join(root, 'src', 'data', 'patterns');
const base = (process.argv[2] || 'http://localhost:3000').replace(/\/$/, '');

const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const topics = fs
  .readdirSync(DIR)
  .filter((f) => f.endsWith('.json') && !['recognizer.json', 'path.json', 'nav.json'].includes(f))
  .map((f) => readJson(path.join(DIR, f)));
const pathData = readJson(path.join(DIR, 'path.json'));

const failures = [];
const fail = (where, msg) => failures.push(`${where}：${msg}`);
let checks = 0;
const ok = (cond, where, msg) => {
  checks++;
  if (!cond) fail(where, msg);
};

async function get(url) {
  try {
    const res = await fetch(base + url, { redirect: 'manual' });
    return { status: res.status, body: await res.text() };
  } catch (e) {
    return { status: 0, body: '', error: String(e) };
  }
}

const BAD = [/\bundefined\b/, /\bNaN\b/, /\[object Object\]/];
const noBad = (page, where, html) => {
  // 去掉 <script>（Next 會把序列化資料放在裡面，可能合法地含有 undefined）
  const visible = html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '');
  for (const re of BAD) ok(!re.test(visible), where, `頁面出現 ${re}`);
};

// 題庫：題號 -> 存在與否（題單題數應與資料一致）
const catalog = readJson(path.join(DIR, '..', 'allTopicsData.json'));
const inCatalog = new Set();
for (const t of catalog) for (const c of t) for (const s of c.subsections) for (const p of s.problems) inCatalog.add(Number(p.number));

const first = await get('/patterns');
if (first.status === 0) {
  console.error(`✗ 連不上 ${base}（${first.error}）。請先執行 npm run dev，或把網址當成參數傳進來。`);
  process.exit(2);
}

// ---- 學習路線（總覽）----
{
  const w = '/patterns';
  ok(first.status === 200, w, `狀態 ${first.status}，應該是 200`);
  for (const [needle, what] of [['pt-path', '學習路線'], ['pt-entry', '題型辨識器入口']])
    ok(first.body.includes(needle), w, `缺少${what}區塊（找不到 ${needle}）`);
  ok(first.body.includes('/patterns/recognizer'), w, '總覽沒有連到題型辨識器');
  noBad(w, w, first.body);
  for (const t of topics) {
    ok(first.body.includes(`/patterns/topic/${t.topic.id}`), w, `總覽沒有連到主題頁 ${t.topic.id}`);
    for (const p of t.patterns) ok(first.body.includes(`/patterns/${p.id}`), w, `總覽沒有連到課程 ${p.id}`);
  }
  for (const stage of pathData.stages) ok(first.body.includes(stage.title), w, `路線圖缺少階段「${stage.title}」`);
}

// ---- 題型辨識器 ----
{
  const w = '/patterns/recognizer';
  const r = await get(w);
  ok(r.status === 200, w, `狀態 ${r.status}，應該是 200`);
  ok(r.body.includes('pt-rec'), w, '缺少辨識器區塊（找不到 pt-rec）');
  noBad(w, w, r.body);
}

// ---- 各主題頁 ----
for (const t of topics) {
  const w = `/patterns/topic/${t.topic.id}`;
  const r = await get(w);
  ok(r.status === 200, w, `狀態 ${r.status}，應該是 200`);
  if (r.status !== 200) continue;
  for (const [needle, what] of [['pt-cards', '課程卡片'], ['pt-crumbs', '所在位置'], ['pt-table', '寫法比較表']])
    ok(r.body.includes(needle), w, `缺少${what}（找不到 ${needle}）`);
  for (const p of t.patterns) ok(r.body.includes(`/patterns/${p.id}`), w, `主題頁沒有連到課程 ${p.id}`);
  noBad(w, w, r.body);
}

// ---- 每一課 ----
const articleLinks = new Set();
for (const t of topics) {
  for (const p of t.patterns) {
    const w = `/patterns/${p.id}`;
    const r = await get(w);
    ok(r.status === 200, w, `狀態 ${r.status}，應該是 200`);
    if (r.status !== 200) continue;
    for (const [needle, what] of [['pt-keycard', '解題關鍵卡'], ['pt-steps', '暴力解到優化'], ['pt-plist', '題單'], ['pt-pits', '常見陷阱'], ['pt-nav', '上下課導覽'], ['pt-toc', '本課目錄'], ['pt-zone', '分區標題'], ['pt-crumbs', '所在位置']])
      ok(r.body.includes(needle), w, `缺少${what}（找不到 ${needle}）`);
    if (p.viz) ok(r.body.includes('pt-viz'), w, '這一課有演示，但頁面沒有演示區');
    else ok(!r.body.includes('class="pt-viz'), w, '這一課沒有演示，頁面卻出現演示區');
    // 本課目錄的每個連結，都要在頁面上找得到對應的區塊
    for (const m of r.body.matchAll(/class="pt-toc"[\s\S]*?<\/nav>/g))
      for (const a of m[0].matchAll(/href="#([^"]+)"/g)) ok(r.body.includes(`id="${a[1]}"`), w, `本課目錄的 #${a[1]} 在頁面上找不到`);
    ok(r.body.includes('pt-codewrap') || r.body.includes('pt-tabs'), w, '缺少程式碼分頁');
    const exampleCount = p.problems.filter((x) => x.role === 'example').length;
    if (exampleCount >= 2) ok(r.body.includes('pt-table'), w, '缺少例題差異表');
    const expected = p.problems.filter((x) => inCatalog.has(x.number)).length;
    const got = (r.body.match(/class="pt-problem[ "]/g) || []).length;
    ok(got === expected, w, `題單題數 ${got}，資料裡有 ${expected} 題`);
    for (const pr of p.problems)
      ok(new RegExp(`LC\\s*(?:<!-- -->)?\\s*${pr.number}\\b`).test(r.body), w, `題單沒有 LC ${pr.number}`);
    noBad(w, w, r.body);
    if (p.article) articleLinks.add(p.article.href);
  }
}
for (const n of pathData.stages.flatMap((s) => s.nodes)) if (n.fallback) articleLinks.add(n.fallback.href);

// ---- 文章連結、404 ----
for (const href of articleLinks) {
  const r = await get(href);
  ok(r.status === 200, href, `文章連結狀態 ${r.status}`);
}
{
  const r = await get('/patterns/topic/this-topic-does-not-exist');
  ok(r.status === 404, '/patterns/topic/this-topic-does-not-exist', `未知的主題應回 404，實際 ${r.status}`);
}
{
  const r = await get('/patterns/this-lesson-does-not-exist');
  ok(r.status === 404, '/patterns/this-lesson-does-not-exist', `未知的課應回 404，實際 ${r.status}`);
}

if (failures.length) {
  console.error(`✗ ${failures.length} 項失敗（共 ${checks} 項檢查）：`);
  failures.forEach((f) => console.error('  - ' + f));
  process.exit(1);
}
const lessons = topics.reduce((n, t) => n + t.patterns.length, 0);
console.log(`✓ ${base}：路線總覽 + 辨識器 + ${topics.length} 個主題頁 + ${lessons} 課 + ${articleLinks.size} 個文章連結，${checks} 項檢查全部通過`);
