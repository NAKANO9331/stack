import { createEmptyCard, dateDiffInDays, fsrs, Rating, type Card, type Grade } from 'ts-fsrs';
import { localDay, shiftDay } from '@/lib/dates';
import { UNKNOWN_AT, isImported, type ProblemRecord, type Result } from '@/features/journal/model';

const MAX_INTERVAL = 365;

/**
 * 複習排程。使用 FSRS（Anki 也採用的間隔複習演算法），預設讓記得的機率維持在 90%。
 *
 * 排程完全由作答紀錄重算，不另外儲存：換裝置、合併紀錄或日後更換演算法，都不需要轉換資料。
 */
const scheduler = fsrs({
  request_retention: 0.9,
  // 一題要花幾十分鐘，不像單字卡會在幾分鐘後重來，所以最短間隔是一天
  enable_short_term: false,
  // 關閉隨機浮動，同樣的紀錄在每台裝置算出同一天
  enable_fuzz: false,
  maximum_interval: MAX_INTERVAL,
});

const GRADE: Record<Result, Grade> = { solved: Rating.Good, hinted: Rating.Hard, failed: Rating.Again };

/** 下一次複習的日期（YYYY-MM-DD，使用者時區） */
export function nextReviewDay(record: ProblemRecord): string {
  let card: Card = createEmptyCard(new Date(record.attempts[0].at));
  for (const a of record.attempts) card = scheduler.next(card, new Date(a.at), GRADE[a.result]).card;
  // 套件為了讓不同評分的間隔不相同，可能比上限多一天
  return shiftDay(localDay(record.last.at), Math.min(card.scheduled_days, MAX_INTERVAL));
}

export function daysBetween(from: string, to: string): number {
  return dateDiffInDays(new Date(`${from}T00:00:00Z`), new Date(`${to}T00:00:00Z`));
}

export interface DueReview {
  problemId: string;
  day: string;
}

/**
 * 到期的複習，最該先做的排前面：
 * 1. 上次沒寫出來的
 * 2. 用新流程記錄過的
 * 3. 從舊版打勾轉換來的（不知道當時會不會寫，慢慢補）
 * 同一類先做逾期最久的。
 */
export function dueReviews(records: ReadonlyMap<string, ProblemRecord>, today: string): DueReview[] {
  const due: (DueReview & { rank: number })[] = [];
  for (const [problemId, record] of records) {
    const day = nextReviewDay(record);
    if (day > today) continue;
    const rank = record.last.result === 'failed' ? 0 : isImported(record.last) || record.last.at === UNKNOWN_AT ? 2 : 1;
    due.push({ problemId, day, rank });
  }
  return due
    .sort((a, b) => a.rank - b.rank || (a.day < b.day ? -1 : a.day > b.day ? 1 : a.problemId < b.problemId ? -1 : 1))
    .map(({ problemId, day }) => ({ problemId, day }));
}
