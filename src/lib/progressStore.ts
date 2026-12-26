import { Chapter, Problem, TopicProgress } from "@/types";
import { topics } from "@/data/topics";
import topicTotals from "@/data/topicTotals.json";
import { allProblems } from "./progress";

/**
 * localStorage 只存「完成紀錄」，題庫結構每次由程式內建的題庫重建：
 * - 勾選時只寫入幾 KB，而不是整份約 800 KB 的題庫
 * - 題庫更新（新增題目、修正標題）後，舊使用者也會看到新內容
 */
export const STORE_KEY = "leetcode-tracker-progress-v4";

export interface StoredTopic {
  /** 題目 id → 完成時間（未知時為空字串） */
  done: Record<string, string>;
  /** 不在內建題庫中的題目（舊版自訂題目），完整保留 */
  extra: Problem[];
}

export interface ProgressStore {
  version: 4;
  topics: Record<number, StoredTopic>;
}

export const emptyStore: ProgressStore = { version: 4, topics: {} };

/** 題庫：topicId - 1 為索引 */
export type Catalog = Chapter[][];

const catalogIdCache = new WeakMap<Catalog, Map<number, Set<string>>>();

function catalogIds(catalog: Catalog, topicId: number): Set<string> {
  let byTopic = catalogIdCache.get(catalog);
  if (!byTopic) {
    byTopic = new Map();
    catalogIdCache.set(catalog, byTopic);
  }
  let ids = byTopic.get(topicId);
  if (!ids) {
    ids = new Set(
      (catalog[topicId - 1] ?? []).flatMap((c) =>
        c.subsections.flatMap((s) => s.problems.map((p) => String(p.id)))
      )
    );
    byTopic.set(topicId, ids);
  }
  return ids;
}

/** 把完整進度壓縮成儲存格式 */
export function compress(progress: TopicProgress[], catalog: Catalog): ProgressStore {
  const store: ProgressStore = { version: 4, topics: {} };
  for (const tp of progress) {
    const known = catalogIds(catalog, tp.topicId);
    const done: Record<string, string> = {};
    const extra: Problem[] = [];
    for (const p of allProblems(tp)) {
      const id = String(p.id);
      if (p.completed) done[id] = p.completedAt ?? "";
      if (!known.has(id) && !extra.some((e) => String(e.id) === id)) {
        extra.push({ ...p, completed: false, completedAt: undefined });
      }
    }
    if (Object.keys(done).length > 0 || extra.length > 0) {
      store.topics[tp.topicId] = { done, extra };
    }
  }
  return store;
}

function withStatus(p: Problem, done: Record<string, string>): Problem {
  const at = done[String(p.id)];
  if (at === undefined) return p.completed ? { ...p, completed: false, completedAt: undefined } : p;
  return { ...p, completed: true, completedAt: at || undefined };
}

// 章節沒有變動時沿用同一個物件，讓 React.memo 能跳過重新渲染
const chapterCache = new WeakMap<Chapter, { key: string; value: Chapter }>();

function buildChapter(chapter: Chapter, done: Record<string, string>, extra: Problem[]): Chapter {
  const mine = extra.filter((p) => p.chapterId === chapter.id);
  const key =
    chapter.subsections
      .flatMap((s) => s.problems)
      .map((p) => done[String(p.id)])
      .join("|") +
    "#" +
    mine.map((p) => `${p.id}:${done[String(p.id)] ?? "-"}`).join("|");
  const cached = chapterCache.get(chapter);
  if (cached?.key === key) return cached.value;

  const value: Chapter = {
    ...chapter,
    subsections: chapter.subsections.map((s) => ({
      ...s,
      problems: [
        ...s.problems,
        ...mine.filter((p) => p.subsectionId === s.id),
      ].map((p) => withStatus(p, done)),
    })),
  };
  chapterCache.set(chapter, { key, value });
  return value;
}

/** 由題庫與完成紀錄重建完整進度 */
export function build(catalog: Catalog, store: ProgressStore): TopicProgress[] {
  return topics.map((topic) => {
    const { done = {}, extra = [] } = store.topics[topic.id] ?? {};
    const chapters = (catalog[topic.id - 1] ?? []).map((c) => buildChapter(c, done, extra));
    const placed = new Set(
      chapters.flatMap((c) => c.subsections.flatMap((s) => s.problems.map((p) => String(p.id))))
    );
    return {
      topicId: topic.id,
      chapters,
      problems: extra.filter((p) => !placed.has(String(p.id))).map((p) => withStatus(p, done)),
    };
  });
}

export interface TopicSummary {
  topicId: number;
  completed: number;
  total: number;
  /** 最近一次完成的時間；沒有紀錄時為空字串 */
  lastAt: string;
}

/**
 * 只用完成紀錄算出各主題的進度，不需要載入約 800 KB 的題庫（首頁使用）。
 * 題數由 scripts/generate-search-index.js 產生到 src/data/topicTotals.json。
 */
export function summarize(store: ProgressStore): TopicSummary[] {
  return topics.map(({ id }) => {
    const topic = store.topics[id];
    const times = Object.values(topic?.done ?? {});
    return {
      topicId: id,
      completed: times.length,
      total: (topicTotals as Record<string, number>)[id] + (topic?.extra.length ?? 0),
      lastAt: times.reduce((a, b) => (a > b ? a : b), ''),
    };
  });
}
