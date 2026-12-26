#!/usr/bin/env node
/**
 * 產生側邊欄用的精簡導覽資料 src/data/patterns/nav.json。
 *
 * 側邊欄是 client 元件；如果直接讀整份課程資料（題單、文字、演示），
 * 會把整包課程 JSON 都打進每個頁面的 bundle。這裡只留「階段 → 主題 → 課程」的名稱與 id。
 *
 *   node scripts/generate/gen-pattern-nav.js          產生
 *   node scripts/generate/gen-pattern-nav.js --check  檢查檔案是否是最新的（npm run test:patterns 會跑）
 */
const fs = require('fs');
const path = require('path');

const DIR = path.join(__dirname, '..', '..', 'src', 'data', 'patterns');
const OUT = path.join(DIR, 'nav.json');

const read = (f) => JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8'));
const topics = new Map(
  fs
    .readdirSync(DIR)
    .filter((f) => f.endsWith('.json') && !['recognizer.json', 'path.json', 'nav.json'].includes(f))
    .map((f) => read(f))
    .map((d) => [d.topic.id, d])
);

const nav = {
  stages: read('path.json').stages.map((stage) => ({
    id: stage.id,
    title: stage.title,
    nodes: stage.nodes.map((node) => {
      const t = node.topic ? topics.get(node.topic) : undefined;
      return {
        id: node.id,
        title: node.title,
        topic: t ? t.topic.id : null,
        fallback: node.fallback ?? null,
        lessons: t
          ? [...t.patterns].sort((a, b) => a.order - b.order).map((p) => ({ id: p.id, title: p.title }))
          : [],
      };
    }),
  })),
};

const text = JSON.stringify(nav, null, 2) + '\n';

if (process.argv.includes('--check')) {
  const current = fs.existsSync(OUT) ? fs.readFileSync(OUT, 'utf8') : '';
  if (current !== text) {
    console.error('✗ src/data/patterns/nav.json 不是最新的，請執行：node scripts/generate/gen-pattern-nav.js');
    process.exit(1);
  }
  console.log('✓ nav.json 是最新的');
} else {
  fs.writeFileSync(OUT, text);
  console.log(`已產生 ${path.relative(process.cwd(), OUT)}`);
}
