#!/usr/bin/env node
/**
 * 檢查「技巧課程」資料是否自洽：
 *   node scripts/check/validate-patterns.js
 * 有任何錯誤會以非 0 結束，可接在 CI 或 build 前。
 */
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..', '..');
const read = (p) => JSON.parse(fs.readFileSync(path.join(root, p), 'utf8'));
const exists = (p) => fs.existsSync(path.join(root, p));

const DIR = 'src/data/patterns';
const topicFiles = fs
  .readdirSync(path.join(root, DIR))
  .filter((f) => f.endsWith('.json') && !['recognizer.json', 'path.json', 'nav.json'].includes(f))
  .sort();
const topics = topicFiles.map((f) => ({ file: f, ...read(`${DIR}/${f}`) }));
const recognizer = read(`${DIR}/recognizer.json`);
const catalog = read('src/data/allTopicsData.json');

const errors = [];
const err = (msg) => errors.push(msg);

// 題庫：題號 -> 第一筆（題庫裡有重複 id，取第一筆）
const byNumber = new Map();
for (const topic of catalog)
  for (const chapter of topic)
    for (const sub of chapter.subsections)
      for (const p of sub.problems)
        if (!byNumber.has(String(p.number))) byNumber.set(String(p.number), p);

const traceIds = new Set(
  fs.readdirSync(path.join(root, DIR, 'traces')).filter((f) => f.endsWith('.json')).map((f) => f.replace(/\.json$/, '')),
);
const VIZ = {
  window: new Set(['fixed', 'longest', 'shortest', 'count']),
  search: new Set(['lower', 'monotone', 'answer-min', 'answer-max']),
  trace: traceIds,
};

// /patterns/<id> 是課程網址；這些名稱已經是別的頁面（/patterns/recognizer、/patterns/topic/…）
const RESERVED = new Set(['recognizer', 'topic']);
const patternIds = new Map(); // id -> 所屬主題 id
const seenProblems = new Map();
const allPatterns = [];

for (const data of topics) {
  const t = data.topic;
  const tat = `[${data.file}]`;
  if (!t || !t.id) { err(`${tat} 缺少 topic.id`); continue; }
  if (!VIZ[t.viz]) err(`${tat} topic.viz「${t.viz}」不存在`);
  for (const k of ['title', 'summary']) if (!t[k]) err(`${tat} topic 缺少 ${k}`);
  const deltaKeys = (t.deltaColumns || []).map((c) => c.key);
  if (!deltaKeys.length || (t.deltaColumns || []).some((c) => !c.key || !c.label)) err(`${tat} deltaColumns 每欄都要有 key 與 label`);
  const compareKeys = (t.compareColumns || []).map((c) => c.key);
  if (!compareKeys.length) err(`${tat} compareColumns 不能是空的`);
  for (const k of ['code', 'delta', 'compare', 'vizHint']) if (!t.copy || !t.copy[k]) err(`${tat} topic.copy 缺少 ${k}`);

  const orders = new Set();
  for (const p of data.patterns) {
    const at = `[${p.id}]`;
    allPatterns.push(p);
    if (RESERVED.has(p.id)) err(`${at} id「${p.id}」與其他頁面的網址相同（/patterns/${p.id}）`);
    if (patternIds.has(p.id)) err(`${at} id 重複（也在 ${patternIds.get(p.id)}）`);
    patternIds.set(p.id, t.id);
    if (orders.has(p.order)) err(`${at} order ${p.order} 重複`);
    orders.add(p.order);
    if (p.viz !== undefined && !(VIZ[t.viz] && VIZ[t.viz].has(p.viz))) err(`${at} viz「${p.viz}」不屬於 ${t.viz} 類`);
    for (const k of ['oneLiner', 'state', 'invariant', 'requires'])
      if (!p[k] || !p[k].trim()) err(`${at} 缺少 ${k}`);
    if (!p.signals || p.signals.length < 2) err(`${at} signals 至少要 2 項`);
    if (!p.pitfalls || !p.pitfalls.length) err(`${at} 缺少 pitfalls`);

    const markers = p.markers || t.markers || [];
    if (!markers.length) err(`${at} 沒有宣告 markers（技巧或主題至少要有一處）`);
    if (t.viz === 'trace' && p.viz && !exists(`${DIR}/traces/${p.viz}.json`)) err(`${at} 找不到軌跡檔 traces/${p.viz}.json`);
    const template = `${DIR}/code/${p.id}/template.py`;
    if (!exists(template)) err(`${at} 缺少 ${template}`);
    else {
      const src = fs.readFileSync(path.join(root, template), 'utf8');
      for (const m of markers)
        if (!new RegExp(`#\\s*@${m}\\b`).test(src)) err(`${at} template.py 缺少 # @${m} 標記`);
      const used = new Set([...src.matchAll(/#\s*@([a-z]+)\b/g)].map((x) => x[1]));
      for (const u of used) if (!markers.includes(u)) err(`${at} template.py 用了未宣告的標記 @${u}`);
    }

    if (p.article) {
      const m = /^\/articles\/([^/]+)\/([^/]+)$/.exec(p.article.href);
      if (!m || !exists(`src/content/articles/${m[1]}/${m[2]}.md`)) err(`${at} 文章連結失效：${p.article.href}`);
    }

    const examples = p.problems.filter((x) => x.role === 'example');
    if (examples.length < 2) err(`${at} 至少需要 2 題例題才能做差異對照（目前 ${examples.length}）`);
    for (const pr of p.problems) {
      const pat = `${at} LC ${pr.number}`;
      if (!['example', 'practice', 'challenge'].includes(pr.role)) err(`${pat} role 不合法：${pr.role}`);
      if (!byNumber.has(String(pr.number))) err(`${pat} 不在題庫中`);
      if (seenProblems.has(pr.number)) err(`${pat} 同時出現在 ${seenProblems.get(pr.number)} 與 ${p.id}`);
      seenProblems.set(pr.number, p.id);
      if (pr.role === 'example') {
        if (!pr.delta) err(`${pat} 例題缺少 delta`);
        else {
          for (const k of deltaKeys) if (!pr.delta[k]) err(`${pat} delta 缺少 ${k}`);
          for (const k of Object.keys(pr.delta))
            if (k !== 'why' && !deltaKeys.includes(k)) err(`${pat} delta 有多餘的欄位 ${k}`);
        }
        if (!exists(`${DIR}/code/${p.id}/lc${pr.number}.py`)) err(`${pat} 例題缺少 Python 範例 lc${pr.number}.py`);
      } else if (!pr.note) {
        err(`${pat} 練習與挑戰題需要一句 note（這題的關鍵）`);
      }
    }
  }

  // 對照表：每個技巧各一列，欄位齊全
  const rows = new Set((t.compare || []).map((r) => r.pattern));
  for (const row of t.compare || []) {
    if (!data.patterns.some((p) => p.id === row.pattern)) err(`${tat} compare 指向不存在的技巧：${row.pattern}`);
    for (const k of compareKeys) if (!row.cells || !row.cells[k]) err(`${tat} compare「${row.pattern}」缺少 ${k}`);
  }
  for (const p of data.patterns) if (!rows.has(p.id)) err(`${tat} compare 缺少技巧 ${p.id}`);
}

// 學習路線：節點 id 唯一、先修必須排在前面、每個主題恰好出現一次、規劃中的節點要有可讀的文章
const pathData = read(`${DIR}/path.json`);
const nodeOrder = [];
const topicUse = new Map();
for (const stage of pathData.stages) {
  if (!stage.id || !stage.title || !stage.summary) err(`path 階段 ${stage.id} 缺少 id/title/summary`);
  if (!stage.nodes || !stage.nodes.length) err(`path 階段 ${stage.id} 沒有節點`);
  for (const node of stage.nodes || []) {
    const at = `[path:${node.id}]`;
    if (nodeOrder.includes(node.id)) err(`${at} 節點 id 重複`);
    for (const a of node.after || [])
      if (!nodeOrder.includes(a)) err(`${at} 先修「${a}」不存在，或沒有排在它前面`);
    nodeOrder.push(node.id);
    if (!node.title || !node.why) err(`${at} 缺少 title 或 why`);
    if (node.topic) {
      if (!topics.some((t) => t.topic.id === node.topic)) err(`${at} topic「${node.topic}」沒有對應的課程資料`);
      if (topicUse.has(node.topic)) err(`${at} topic「${node.topic}」同時出現在 ${topicUse.get(node.topic)}`);
      topicUse.set(node.topic, node.id);
    } else {
      if (!node.fallback) err(`${at} 還沒有課程，需要 fallback 文章`);
    }
    if (node.fallback) {
      const m = /^\/articles\/([^/]+)\/([^/]+)$/.exec(node.fallback.href);
      if (!m || !exists(`src/content/articles/${m[1]}/${m[2]}.md`)) err(`${at} fallback 文章連結失效：${node.fallback.href}`);
    }
  }
}
for (const t of topics) if (!topicUse.has(t.topic.id)) err(`主題 ${t.topic.id} 沒有出現在學習路線（path.json）`);

// 辨識器：每個節點可到達、每個選項有去處、所有結論都指向存在的技巧
const nodes = recognizer.nodes;
if (!nodes[recognizer.start]) err(`recognizer.start「${recognizer.start}」不存在`);
const reached = new Set();
const visit = (id, trail) => {
  if (trail.includes(id)) return err(`recognizer 有迴圈：${[...trail, id].join(' → ')}`);
  if (!nodes[id]) return err(`recognizer 指向不存在的節點：${id}`);
  reached.add(id);
  for (const o of nodes[id].options) {
    if (!o.next === !o.result) err(`recognizer 節點 ${id} 的選項「${o.label}」必須恰好有 next 或 result 其中之一`);
    if (o.next) visit(o.next, [...trail, id]);
    if (o.result && o.result.kind === 'pattern') {
      if (!patternIds.has(o.result.pattern)) err(`recognizer 結論指向不存在的技巧：${o.result.pattern}`);
      if (o.result.anchor === 'exactly') {
        const target = allPatterns.find((x) => x.id === o.result.pattern);
        if (!target || !target.exactly) err(`recognizer 指向 ${o.result.pattern}#exactly，但該技巧沒有 exactly 區塊`);
      }
    }
  }
};
if (nodes[recognizer.start]) visit(recognizer.start, []);
for (const id of Object.keys(nodes)) if (!reached.has(id)) err(`recognizer 節點 ${id} 從起點無法到達`);
const reachablePatterns = new Set();
for (const n of Object.values(nodes))
  for (const o of n.options) if (o.result && o.result.kind === 'pattern') reachablePatterns.add(o.result.pattern);
for (const id of patternIds.keys()) if (!reachablePatterns.has(id)) err(`技巧 ${id} 無法從辨識器抵達`);

const total = allPatterns.reduce((n, p) => n + p.problems.length, 0);
if (errors.length) {
  console.error(`✗ 發現 ${errors.length} 個問題：`);
  errors.forEach((e) => console.error('  - ' + e));
  process.exit(1);
}
console.log(`✓ ${topics.length} 個主題（路線 ${nodeOrder.length} 個節點）、${allPatterns.length} 個技巧、${total} 題、辨識器 ${Object.keys(nodes).length} 個節點，全部通過`);
