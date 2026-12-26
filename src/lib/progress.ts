import { Problem, TopicProgress } from "@/types";

// 題庫加上完成狀態後的統計。同一題可能出現在多個章節，一律以題目 id 去重。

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
