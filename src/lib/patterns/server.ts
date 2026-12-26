import 'server-only';
import fs from 'fs';
import path from 'path';
import catalog from '@/data/allTopicsData.json';
import type { Chapter } from '@/types';
import type { CodeSampleData, Pattern, ResolvedProblem } from '@/data/patterns';
import { parseTemplate, stripMarkers, type CodeLine } from './templateMarkers';

// 題庫結構：陣列[主題] → 陣列[章節] → subsections → problems
const topics = catalog as unknown as Chapter[][];

type CatalogProblem = Omit<ResolvedProblem, 'role' | 'note' | 'delta'>;

let byNumber: Map<number, CatalogProblem> | null = null;

function problemIndex() {
  if (byNumber) return byNumber;
  byNumber = new Map();
  for (const chapters of topics)
    for (const chapter of chapters)
      for (const sub of chapter.subsections)
        for (const p of sub.problems) {
          const n = Number(p.number);
          // 題庫裡有重複的題目，取第一筆
          if (!byNumber.has(n)) {
            byNumber.set(n, {
              id: p.id,
              topicId: Number(p.topicId),
              number: n,
              title: p.title,
              url: p.url,
              difficulty: p.difficulty,
              isPremium: p.isPremium,
            });
          }
        }
  return byNumber;
}

/** 把技巧裡的題號對應到題庫；題庫裡找不到的題目會被略過（scripts/check/validate-patterns.js 會先擋下） */
export function resolveProblems(pattern: Pattern): ResolvedProblem[] {
  const index = problemIndex();
  const out: ResolvedProblem[] = [];
  for (const ref of pattern.problems) {
    const base = index.get(ref.number);
    if (!base) continue;
    out.push({ ...base, role: ref.role, note: ref.note, delta: ref.delta });
  }
  return out;
}

const CODE_DIR = path.join(process.cwd(), 'src', 'data', 'patterns', 'code');

function readCode(patternId: string, file: string): string | null {
  // patternId 與 file 都來自我們自己的資料，仍然檢查一次，避免路徑跳脫
  if (!/^[\w-]+$/.test(patternId) || !/^[\w.-]+$/.test(file)) return null;
  try {
    return fs.readFileSync(path.join(CODE_DIR, patternId, file), 'utf8');
  } catch {
    return null;
  }
}

/** 模板與各例題的程式碼（Python 必有；C++ 只有部分有） */
export function loadCodeSamples(pattern: Pattern): CodeSampleData[] {
  const samples: CodeSampleData[] = [];
  const template = readCode(pattern.id, 'template.py');
  if (template) {
    samples.push({
      id: 'template',
      label: '模板',
      python: stripMarkers(template),
      cpp: readCode(pattern.id, 'template.cpp'),
    });
  }
  for (const p of pattern.problems) {
    if (p.role !== 'example') continue;
    const py = readCode(pattern.id, `lc${p.number}.py`);
    if (!py) continue;
    samples.push({
      id: `lc${p.number}`,
      label: `LC ${p.number}`,
      python: py.replace(/\n$/, ''),
      cpp: readCode(pattern.id, `lc${p.number}.cpp`)?.replace(/\n$/, '') ?? null,
    });
  }
  return samples;
}

/** 視覺化的程式碼面板：模板去掉 docstring，保留 phase 標記 */
export function loadVizCode(pattern: Pattern): CodeLine[] {
  const template = readCode(pattern.id, 'template.py');
  return template ? parseTemplate(template, { dropDocstring: true }) : [];
}
