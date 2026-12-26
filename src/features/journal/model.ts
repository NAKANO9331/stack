import { z } from 'zod';

/**
 * 作答日誌：所有進度都由「作答紀錄」推算，不另外儲存完成狀態。
 *
 * 紀錄只新增不修改，取消則標記為 voided。這讓合併兩台裝置的資料變成單純的聯集：
 * 不論順序、不論重複幾次，結果都相同，所以不需要詢問使用者要保留哪一邊。
 */

export const RESULTS = ['solved', 'hinted', 'failed'] as const;
export type Result = (typeof RESULTS)[number];

export const RESULT_LABEL: Record<Result, string> = {
  solved: '自己寫出來',
  hinted: '看了提示',
  failed: '沒寫出來',
};

/** 舊版進度有些沒有記錄完成時間 */
export const UNKNOWN_AT = '1970-01-01T00:00:00.000Z';

const timestamp = z.iso.datetime().transform((s) => new Date(s).toISOString());
const problemId = z.string().min(1).max(64);

export const attemptSchema = z.object({
  id: z.string().min(1).max(80),
  problemId,
  result: z.enum(RESULTS),
  at: timestamp,
  voided: z.boolean().default(false),
});
export type Attempt = z.infer<typeof attemptSchema>;

export const NOTE_MAX = 2000;
export const noteSchema = z.object({ problemId, text: z.string().max(NOTE_MAX), updatedAt: timestamp });
export type Note = z.infer<typeof noteSchema>;

export interface Journal {
  attempts: Attempt[];
  notes: Note[];
}

export const emptyJournal: Journal = { attempts: [], notes: [] };

const importId = (problemId: string) => `import:${problemId}`;
export const isImported = (a: Attempt) => a.id.startsWith('import:');

/** 從舊版進度轉換；id 固定，所以在多台裝置各轉換一次也只會有一筆 */
export function importedAttempt(problemId: string, completedAt?: string): Attempt {
  const time = completedAt ? Date.parse(completedAt) : NaN;
  const at = Number.isNaN(time) ? UNKNOWN_AT : new Date(time).toISOString();
  return { id: importId(problemId), problemId, result: 'solved', at, voided: false };
}

const compareText = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);

/** 同一筆紀錄的兩個版本。內容只有轉換而來的紀錄可能不同（同一題在兩個主題的完成時間），取較早的已知時間 */
function mergeAttempt(a: Attempt, b: Attempt): Attempt {
  const rank = (x: Attempt) => (x.at === UNKNOWN_AT ? '~' : x.at) + x.result + x.problemId;
  const kept = compareText(rank(a), rank(b)) <= 0 ? a : b;
  return { ...kept, voided: a.voided || b.voided };
}

function mergeNote(a: Note, b: Note): Note {
  return (compareText(a.updatedAt, b.updatedAt) || compareText(a.text, b.text)) >= 0 ? a : b;
}

function union<T>(lists: T[][], key: (item: T) => string, merge: (a: T, b: T) => T): T[] {
  const byKey = new Map<string, T>();
  for (const list of lists)
    for (const item of list) {
      const existing = byKey.get(key(item));
      byKey.set(key(item), existing ? merge(existing, item) : item);
    }
  return [...byKey.values()];
}

/** 合併兩份日誌：滿足交換律、結合律與冪等律 */
export function mergeJournals(a: Journal, b: Journal): Journal {
  return {
    attempts: union([a.attempts, b.attempts], (x) => x.id, mergeAttempt).sort(
      (x, y) => compareText(x.at, y.at) || compareText(x.id, y.id)
    ),
    notes: union([a.notes, b.notes], (x) => x.problemId, mergeNote).sort((x, y) => compareText(x.problemId, y.problemId)),
  };
}

export interface ProblemRecord {
  /** 有效的作答，由舊到新 */
  attempts: Attempt[];
  last: Attempt;
  /** 曾經做出來過（包含看提示）；之後複習失敗也不會收回 */
  completed: boolean;
  /** 第一次做出來的時間；舊資料沒有記錄時為 undefined */
  completedAt?: string;
}

/** 由日誌推算每一題的狀態 */
export function problemRecords(journal: Journal): Map<string, ProblemRecord> {
  const byProblem = new Map<string, Attempt[]>();
  for (const a of journal.attempts) {
    if (a.voided) continue;
    const list = byProblem.get(a.problemId);
    if (list) list.push(a);
    else byProblem.set(a.problemId, [a]);
  }
  const records = new Map<string, ProblemRecord>();
  for (const [id, attempts] of byProblem) {
    attempts.sort((x, y) => compareText(x.at, y.at) || compareText(x.id, y.id));
    const first = attempts.find((a) => a.result !== 'failed');
    records.set(id, {
      attempts,
      last: attempts[attempts.length - 1],
      completed: !!first,
      completedAt: first && first.at !== UNKNOWN_AT ? first.at : undefined,
    });
  }
  return records;
}
