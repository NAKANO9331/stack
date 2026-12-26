import { localDay } from '@/lib/dates';
import type { ProblemRecord } from '@/features/journal/model';
import { dueReviews } from './schedule';

/** 每天預設的份量：一題常要半小時，太多會讓人放棄。做完後可以自己再要 */
export const DAILY_REVIEWS = 3;
export const DAILY_NEW = 2;

export interface TodayPlan {
  reviews: string[];
  fresh: string[];
  /** 今天已經做的題目，由舊到新 */
  done: string[];
  /** 還有更多到期的複習沒有列出 */
  moreReviews: boolean;
}

/**
 * 今天該做什麼。
 * @param candidates 新題的候選，依建議順序；可包含已做過的，會自動略過
 * @param extra 使用者按「再來一些」的次數
 */
export function planToday(
  records: ReadonlyMap<string, ProblemRecord>,
  candidates: readonly string[],
  today: string,
  extra = 0
): TodayPlan {
  const done: { id: string; at: string; review: boolean }[] = [];
  for (const [id, r] of records) {
    if (localDay(r.last.at) !== today) continue;
    done.push({ id, at: r.last.at, review: r.attempts.some((a) => localDay(a.at) < today) });
  }
  const reviewedToday = done.filter((d) => d.review).length;
  const newToday = done.length - reviewedToday;

  const due = dueReviews(records, today).map((d) => d.problemId);
  const reviews = due.slice(0, Math.max(0, DAILY_REVIEWS * (1 + extra) - reviewedToday));
  const fresh = [...new Set(candidates)]
    .filter((id) => !records.has(id))
    .slice(0, Math.max(0, DAILY_NEW * (1 + extra) - newToday));

  return {
    reviews,
    fresh,
    done: done.sort((a, b) => (a.at < b.at ? -1 : a.at > b.at ? 1 : a.id < b.id ? -1 : 1)).map((d) => d.id),
    moreReviews: due.length > reviews.length,
  };
}
