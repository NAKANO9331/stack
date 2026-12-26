import { z } from 'zod';
import { fromProgressV4, fromTopicProgress } from './legacy';
import { attemptSchema, emptyJournal, mergeJournals, noteSchema, type Attempt, type Journal, type Note, type Result } from './model';

/** 瀏覽器裡的日誌：存在 localStorage，不登入也能完整使用 */

const KEY = 'stack-journal';
const accountKey = (userId: string) => `${KEY}:${userId}`;

const stateSchema = z.object({
  attempts: z.array(attemptSchema),
  notes: z.array(noteSchema),
  /** 資料屬於哪個帳號；null 表示還沒登入過 */
  owner: z.string().nullable(),
  /** 雲端同步的位置 */
  cursor: z.string().nullable(),
  /** 尚未送到雲端的紀錄 id 與筆記的題目 id */
  outbox: z.object({ attempts: z.array(z.string()), notes: z.array(z.string()) }),
});
export type JournalState = z.infer<typeof stateSchema>;

export const emptyState: JournalState = { ...emptyJournal, owner: null, cursor: null, outbox: { attempts: [], notes: [] } };

const everything = (j: Journal) => ({ attempts: j.attempts.map((a) => a.id), notes: j.notes.map((n) => n.problemId) });

function readJson(key: string): unknown {
  try {
    return JSON.parse(localStorage.getItem(key) ?? 'null');
  } catch {
    return null;
  }
}

function read(key: string): JournalState | null {
  const raw = localStorage.getItem(key);
  if (raw === null) return null;
  const parsed = stateSchema.safeParse(readJson(key));
  if (parsed.success) return parsed.data;
  // 不應該發生；先留一份原始內容再重新開始，避免資料直接消失
  localStorage.setItem(`${key}:damaged`, raw);
  return null;
}

/** 第一次使用新版：把舊版留在瀏覽器的進度轉過來。舊資料不刪除 */
function importLegacy(): JournalState {
  const journal = [
    fromProgressV4(readJson('leetcode-tracker-progress-v4')),
    fromTopicProgress(readJson('leetcode-tracker-progress-v3')),
    fromTopicProgress(readJson('leetcode-tracker-progress')),
  ].reduce(mergeJournals);
  const owner = (readJson('leetcode-tracker-sync') as { userId?: unknown } | null)?.userId;
  return { ...emptyState, ...journal, owner: typeof owner === 'string' ? owner : null, outbox: everything(journal) };
}

let state: JournalState | null = null;
const listeners = new Set<() => void>();
const notify = () => listeners.forEach((l) => l());

export function getState(): JournalState {
  return (state ??= read(KEY) ?? importLegacy());
}

export function subscribe(listener: () => void): () => void {
  if (listeners.size === 0) window.addEventListener('storage', onStorage);
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
    if (listeners.size === 0) window.removeEventListener('storage', onStorage);
  };
}

function onStorage(event: StorageEvent) {
  if (event.key !== KEY && event.key !== null) return;
  state = null;
  notify();
}

/** 更新前先讀最新內容：另一個分頁可能剛寫入 */
export function update(change: (current: JournalState) => JournalState): void {
  state = change(read(KEY) ?? getState());
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
  } catch (error) {
    // 空間不足或無痕模式：這次開啟期間仍可使用
    console.error('Failed to save journal:', error);
  }
  notify();
}

const addTo = (list: string[], id: string) => (list.includes(id) ? list : [...list, id]);

function merge(current: JournalState, change: Partial<Journal>): JournalState {
  return { ...current, ...mergeJournals(current, { ...emptyJournal, ...change }) };
}

// ── 使用者的操作 ──────────────────────────────

export function recordAttempt(problemId: string, result: Result): Attempt {
  const attempt: Attempt = { id: crypto.randomUUID(), problemId, result, at: new Date().toISOString(), voided: false };
  update((s) => ({ ...merge(s, { attempts: [attempt] }), outbox: { ...s.outbox, attempts: addTo(s.outbox.attempts, attempt.id) } }));
  return attempt;
}

export function voidAttempt(attempt: Attempt): void {
  update((s) => ({
    ...merge(s, { attempts: [{ ...attempt, voided: true }] }),
    outbox: { ...s.outbox, attempts: addTo(s.outbox.attempts, attempt.id) },
  }));
}

export function saveNote(problemId: string, text: string): void {
  const note: Note = { problemId, text, updatedAt: new Date().toISOString() };
  update((s) => ({ ...merge(s, { notes: [note] }), outbox: { ...s.outbox, notes: addTo(s.outbox.notes, problemId) } }));
}

// ── 雲端同步 ─────────────────────────────────

/**
 * 登入帳號後，決定本地資料如何處理：
 * - 還沒登入過，或同一個帳號：直接沿用
 * - 屬於另一個帳號：先收起來，換成這個帳號之前留下的資料，兩個帳號不會混在一起
 */
export function attachAccount(userId: string): void {
  const current = getState();
  if (current.owner === userId) return;
  if (current.owner !== null) {
    localStorage.setItem(accountKey(current.owner), JSON.stringify(current));
    update(() => read(accountKey(userId)) ?? { ...emptyState, owner: userId });
    return;
  }
  // 從頭同步一次，把登入前的紀錄全部送上去
  update((s) => ({ ...s, owner: userId, cursor: null, outbox: everything(s) }));
}

/** 套用雲端回應；送出期間又改動的項目仍留在待送清單 */
export function applySync(userId: string, sent: Journal, response: Journal & { cursor: string }): void {
  update((s) => {
    // 等待回應時換了帳號，這份回應不屬於目前的資料
    if (s.owner !== userId) return s;
    const merged = merge(s, response);
    const delivered = (before: { voided?: boolean; updatedAt?: string }, after?: { voided?: boolean; updatedAt?: string }) =>
      before.voided === after?.voided && before.updatedAt === after?.updatedAt;
    const attempts = new Map(s.attempts.map((a) => [a.id, a]));
    const notes = new Map(s.notes.map((n) => [n.problemId, n]));
    const doneAttempts = new Set(sent.attempts.filter((a) => delivered(a, attempts.get(a.id))).map((a) => a.id));
    const doneNotes = new Set(sent.notes.filter((n) => delivered(n, notes.get(n.problemId))).map((n) => n.problemId));
    return {
      ...merged,
      cursor: response.cursor,
      outbox: {
        attempts: s.outbox.attempts.filter((id) => !doneAttempts.has(id)),
        notes: s.outbox.notes.filter((id) => !doneNotes.has(id)),
      },
    };
  });
}

/** 測試用：清掉記憶體中的狀態，模擬重新開啟網頁 */
export function resetForTest(): void {
  state = null;
}
