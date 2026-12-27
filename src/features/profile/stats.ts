import { problemRecords, UNKNOWN_AT, type Attempt } from '@/features/journal/model';
import { summarizeTopics, type TopicMembers, type TopicSummary } from '@/features/catalog/progress';
import { dayIn, shiftDay, streaksOfDays } from '@/lib/dates';
import { PROBLEM_LEVELS, problemLevel, type ProblemLevel } from '@/lib/problemCategories';

export const WEEKS = 53;
const RECENT = 10;

/** 可以公開的資料。不含筆記，也不透露哪些題看了提示或沒寫出來 */
export interface PublicStats {
  completed: number;
  total: number;
  /** 完成之後又再做出來的次數 */
  reviews: number;
  streak: { current: number; longest: number };
  levels: { level: ProblemLevel; completed: number }[];
  topics: TopicSummary[];
  /** 由舊到新，從星期日開始的每日題數；最後一天是今天 */
  days: { day: string; count: number }[];
  /** 最近完成的題目 id 與第一次完成的日期 */
  recent: { problemId: string; day: string }[];
}

export function publicStats(attempts: Attempt[], members: TopicMembers, timeZone: string, now = new Date()): PublicStats {
  const catalog = new Set(Object.values(members).flat().map((n) => `lc${n}`));
  const toDay = dayIn(timeZone);
  // 沒寫出來的紀錄從一開始就排除，後面的統計不可能洩漏
  const done = attempts.filter((a) => a.result !== 'failed' && catalog.has(a.problemId));
  const records = problemRecords({ attempts: done, notes: [] });

  const perDay = new Map<string, Set<string>>();
  let reviews = 0;
  for (const r of records.values()) {
    reviews += r.attempts.length - 1;
    for (const a of r.attempts) {
      if (a.at === UNKNOWN_AT) continue;
      const day = toDay(a.at);
      perDay.set(day, (perDay.get(day) ?? new Set()).add(a.problemId));
    }
  }

  const today = toDay(now);
  const weekday = new Date(`${today}T00:00:00Z`).getUTCDay();
  const length = (WEEKS - 1) * 7 + weekday + 1;
  const days = Array.from({ length }, (_, i) => shiftDay(today, i - length + 1));

  return {
    completed: records.size,
    total: catalog.size,
    reviews,
    streak: streaksOfDays(new Set(perDay.keys()), today),
    levels: PROBLEM_LEVELS.map(({ id }) => ({
      level: id,
      completed: [...records.keys()].filter((p) => problemLevel(p.slice(2)) === id).length,
    })),
    topics: summarizeTopics(members, records),
    days: days.map((day) => ({ day, count: perDay.get(day)?.size ?? 0 })),
    recent: [...records]
      .flatMap(([problemId, r]) => (r.completedAt ? [{ problemId, at: r.completedAt }] : []))
      .sort((a, b) => (a.at < b.at ? 1 : -1))
      .slice(0, RECENT)
      .map(({ problemId, at }) => ({ problemId, day: toDay(at) })),
  };
}

const LEVEL_COLORS = ['#ebedf0', '#b3d7ff', '#66b0ff', '#0071e3', '#004a94'];
/** 熱力圖顏色：0、1、2–3、4–5、6 題以上 */
export const heatColor = (count: number) => LEVEL_COLORS[count === 0 ? 0 : count === 1 ? 1 : count <= 3 ? 2 : count <= 5 ? 3 : 4];
