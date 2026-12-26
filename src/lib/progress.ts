import { Problem, TopicProgress } from "@/types";

// 進度比對與合併的純函式（前後端共用）。一律以題目 id 比對，不依賴陣列位置。

export function allProblems(tp: TopicProgress): Problem[] {
  return [
    ...(tp.problems ?? []),
    ...(tp.chapters ?? []).flatMap((c) =>
      (c.subsections ?? []).flatMap((s) => s.problems ?? [])
    ),
  ];
}

/** 題數統計；同一題可能出現在多個章節，以 id 去重 */
export function topicStats(tp?: TopicProgress) {
  if (!tp) return { completed: 0, total: 0, percentage: 0 };
  const all = new Map<string, boolean>();
  for (const p of allProblems(tp)) all.set(String(p.id), !!p.completed || !!all.get(String(p.id)));
  const total = all.size;
  const completed = [...all.values()].filter(Boolean).length;
  return { completed, total, percentage: total > 0 ? (completed / total) * 100 : 0 };
}

/** 已完成的題目（以 id 去重） */
export function completedProblems(tp: TopicProgress): Problem[] {
  const seen = new Map<string, Problem>();
  for (const p of allProblems(tp)) if (p.completed && !seen.has(String(p.id))) seen.set(String(p.id), p);
  return [...seen.values()];
}

/** 已完成題目的指紋；內容相同時必定相等，與題目順序無關 */
export function fingerprint(tp: TopicProgress): string {
  const ids = new Set(allProblems(tp).filter((p) => p.completed).map((p) => String(p.id)));
  return [...ids].sort().join(",");
}

function mapProblems(tp: TopicProgress, fn: (p: Problem) => Problem): TopicProgress {
  return {
    ...tp,
    problems: (tp.problems ?? []).map(fn),
    chapters: (tp.chapters ?? []).map((c) => ({
      ...c,
      subsections: c.subsections.map((s) => ({ ...s, problems: s.problems.map(fn) })),
    })),
  };
}

/**
 * 以 base 的題庫結構套用 source 的完成狀態。
 * replace：完全採用 source；union：任一邊完成即算完成。
 * source 獨有的題目（自訂題目）會保留下來，不會遺失。
 */
export function applyProgress(
  base: TopicProgress,
  source: TopicProgress,
  mode: "replace" | "union"
): TopicProgress {
  const baseProblems = allProblems(base);
  const sourceProblems = allProblems(source);
  const baseIds = new Set(baseProblems.map((p) => String(p.id)));
  const baseNumbers = new Set(baseProblems.map((p) => String(p.number)));

  const done = new Map<string, Problem>();
  // 題號僅用於相容沒有相同 id 的舊版資料
  const doneByNumber = new Map<string, Problem>();
  for (const p of sourceProblems) {
    if (!p.completed) continue;
    done.set(String(p.id), p);
    if (p.number && !baseIds.has(String(p.id))) doneByNumber.set(String(p.number), p);
  }

  const result = mapProblems(base, (p) => {
    const hit = done.get(String(p.id)) ?? doneByNumber.get(String(p.number));
    if (hit) {
      const own = mode === "union" && p.completed ? p.completedAt : undefined;
      return { ...p, completed: true, completedAt: own ?? hit.completedAt ?? p.completedAt };
    }
    return mode === "replace" ? { ...p, completed: false, completedAt: undefined } : p;
  });

  for (const p of sourceProblems) {
    if (baseIds.has(String(p.id)) || baseNumbers.has(String(p.number))) continue;
    const subsection = result.chapters
      .find((c) => c.id === p.chapterId)
      ?.subsections.find((s) => s.id === p.subsectionId);
    (subsection ?? result).problems.push(p);
  }
  return result;
}

export type SyncDecision = "same" | "pull" | "push" | "conflict" | "skip";

/** 三方比對：上次同步的狀態(base)、本地、雲端 */
export function decideSync(args: {
  localFp: string;
  cloud?: { fp: string; updatedAt: string };
  base?: { fp: string; updatedAt: string };
  /** 本地資料屬於另一個帳號，不可自動上傳 */
  foreign?: boolean;
}): SyncDecision {
  const { localFp, cloud, base, foreign } = args;
  if (!cloud) {
    if (!localFp) return "skip";
    return foreign ? "conflict" : "push";
  }
  if (cloud.fp === localFp) return "same";
  if (base && base.fp === localFp) return "pull";
  if (base && base.updatedAt === cloud.updatedAt) return "push";
  if (!base && !localFp) return "pull";
  if (!base && !cloud.fp && !foreign) return "push";
  return "conflict";
}
