import { topics } from '@/data/topics';
import type { ProblemRecord } from '@/features/journal/model';
import type { Chapter, Problem, TopicProgress } from '@/types';

/** 題庫：topicId - 1 為索引 */
export type Catalog = Chapter[][];
type Records = ReadonlyMap<string, ProblemRecord>;

function withStatus(p: Problem, records: Records): Problem {
  const record = records.get(p.id);
  return record ? { ...p, completed: record.completed, completedAt: record.completedAt } : p;
}

// 章節沒有變動時沿用同一個物件，讓 React.memo 能跳過重新渲染
const chapterCache = new WeakMap<Chapter, { key: string; value: Chapter }>();

function buildChapter(chapter: Chapter, records: Records): Chapter {
  const key = chapter.subsections
    .flatMap((s) => s.problems)
    .map((p) => {
      const r = records.get(p.id);
      return r ? `${r.completed}${r.completedAt}` : '';
    })
    .join('|');
  const cached = chapterCache.get(chapter);
  if (cached?.key === key) return cached.value;
  const value: Chapter = {
    ...chapter,
    subsections: chapter.subsections.map((s) => ({ ...s, problems: s.problems.map((p) => withStatus(p, records)) })),
  };
  chapterCache.set(chapter, { key, value });
  return value;
}

/** 把作答狀態套到題庫上。同一題出現在多個主題時狀態一致：做過一次就全部算完成 */
export function buildProgress(catalog: Catalog, records: Records): TopicProgress[] {
  return topics.map(({ id }) => ({
    topicId: id,
    chapters: (catalog[id - 1] ?? []).map((c) => buildChapter(c, records)),
    problems: [],
  }));
}

/** 每個主題有哪些題號（scripts/build/generate-search-index.js 產生），不需要載入整個題庫 */
export type TopicMembers = Record<string, number[]>;

export interface TopicSummary {
  topicId: number;
  completed: number;
  total: number;
}

export function summarizeTopics(members: TopicMembers, records: Records): TopicSummary[] {
  return topics.map(({ id }) => {
    const numbers = members[id] ?? [];
    return { topicId: id, completed: numbers.filter((n) => records.get(`lc${n}`)?.completed).length, total: numbers.length };
  });
}

/**
 * 最近在練習的主題。同一題常屬於好幾個主題，所以看最近幾題大多落在哪裡；
 * 一樣多時選題數較少（較專門）的。還沒開始時為第一個主題。
 */
export function currentTopic(members: TopicMembers, records: Records): number {
  const recent = [...records.values()]
    .sort((a, b) => (a.last.at < b.last.at ? 1 : -1))
    .slice(0, 8)
    .map((r) => Number(r.last.problemId.replace(/^lc/, '')));
  const scored = topics
    .map(({ id }) => {
      const numbers = members[id] ?? [];
      // 最近一題一定要在裡面，剛換主題時才會跟著換
      return { id, size: numbers.length, score: numbers.includes(recent[0]) ? recent.filter((n) => numbers.includes(n)).length : 0 };
    })
    .filter((t) => t.score > 0)
    .sort((a, b) => b.score - a.score || a.size - b.size);
  return scored[0]?.id ?? topics[0].id;
}
