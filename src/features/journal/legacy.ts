import { importedAttempt, mergeJournals, type Journal } from './model';

/** 舊版資料裡的題目；只取需要的欄位，其餘不信任 */
interface LegacyProblem {
  id?: unknown;
  number?: unknown;
  completed?: unknown;
  completedAt?: unknown;
}

const asArray = (value: unknown): Record<string, unknown>[] =>
  Array.isArray(value) ? value.filter((v) => v && typeof v === 'object') : [];

const text = (value: unknown) => (typeof value === 'string' && value ? value : undefined);

function problemIdOf(p: LegacyProblem): string | undefined {
  const number = String(p.number ?? '');
  const id = /^\d+$/.test(number) ? `lc${number}` : String(p.id ?? '');
  return id && id.length <= 64 ? id : undefined;
}

/** 舊版的完整進度（每個主題一包，題目放在 chapters.subsections.problems 或 problems） */
export function fromTopicProgress(data: unknown): Journal {
  const attempts = asArray(data).flatMap((topic) =>
    [
      ...asArray(topic.problems),
      ...asArray(topic.chapters).flatMap((c) => asArray(c.subsections).flatMap((s) => asArray(s.problems))),
    ].flatMap((p: LegacyProblem) => {
      const id = p.completed === true ? problemIdOf(p) : undefined;
      return id ? [importedAttempt(id, text(p.completedAt))] : [];
    })
  );
  // 經過一次合併，同一題只留一筆
  return mergeJournals({ attempts, notes: [] }, { attempts: [], notes: [] });
}

/** 第 4 版的本地格式：{ topics: { 主題: { done: { 題目 id: 完成時間 } } } } */
export function fromProgressV4(data: unknown): Journal {
  const topics = (data as { topics?: unknown } | null)?.topics;
  const attempts = asArray(topics && typeof topics === 'object' ? Object.values(topics) : []).flatMap((topic) =>
    Object.entries((topic.done as Record<string, unknown> | undefined) ?? {}).map(([id, at]) => importedAttempt(id, text(at)))
  );
  return mergeJournals({ attempts, notes: [] }, { attempts: [], notes: [] });
}
