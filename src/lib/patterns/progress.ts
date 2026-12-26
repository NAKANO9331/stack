/**
 * 課程題單與刷題頁共用的完成進度操作。
 *
 * 進度是「依主題、依題目 id」記錄的（見 lib/progressStore.ts）：同一題出現在不同主題時，各主題各自記錄。
 * 課程題單只改這題在題庫中所屬的主題，不去動其他主題裡的同一題。
 * 純函式，沒有 React 相依，方便直接測試。
 */
import type { Problem, TopicProgress } from '@/types';

/** 某主題底下的所有題目（章節內的與舊格式的） */
function problemsOf(tp: TopicProgress): Problem[] {
  return [...tp.problems, ...tp.chapters.flatMap((ch) => ch.subsections.flatMap((s) => s.problems))];
}

export const progressKey = (topicId: number, problemId: string) => `${topicId}:${problemId}`;

/** 所有已完成題目的集合，元素是 `${topicId}:${題目 id}` */
export function completedKeys(progress: TopicProgress[]): Set<string> {
  const keys = new Set<string>();
  for (const tp of progress)
    for (const p of problemsOf(tp)) if (p.completed) keys.add(progressKey(tp.topicId, p.id));
  return keys;
}

/** 把某主題裡的某一題設成指定的完成狀態；其他題目與其他主題原封不動 */
export function setCompleted(
  progress: TopicProgress[],
  topicId: number,
  problemId: string,
  completed: boolean
): TopicProgress[] {
  const update = (p: Problem): Problem => {
    if (p.id !== problemId || p.completed === completed) return p;
    return completed
      ? { ...p, completed: true, completedAt: new Date().toISOString() }
      : { ...p, completed: false, completedAt: undefined };
  };
  return progress.map((tp) =>
    tp.topicId !== topicId
      ? tp
      : {
          ...tp,
          chapters: tp.chapters.map((ch) => ({
            ...ch,
            subsections: ch.subsections.map((s) => ({ ...s, problems: s.problems.map(update) })),
          })),
          problems: tp.problems.map(update),
        }
  );
}
