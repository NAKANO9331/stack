import * as fc from 'fast-check';
import { describe, expect, it } from 'vitest';
import { importedAttempt, problemRecords, type Attempt, type Result } from '@/features/journal/model';
import { daysBetween, dueReviews, nextReviewDay } from '@/features/review/schedule';
import { DAILY_NEW, DAILY_REVIEWS, planToday } from '@/features/review/today';
import { localDay, shiftDay } from '@/lib/dates';

const TODAY = '2026-12-26';
let next = 0;
const on = (problemId: string, day: string, result: Result = 'solved', time = '20:00'): Attempt => ({
  id: `t${next++}`, problemId, result, at: new Date(`${day}T${time}:00+08:00`).toISOString(), voided: false,
});
const records = (...attempts: Attempt[]) => problemRecords({ attempts, notes: [] });
const nextDay = (...attempts: Attempt[]) => nextReviewDay([...records(...attempts).values()][0]);

describe('複習排程', () => {
  it('沒寫出來的最快再出現，自己寫出來的隔最久', () => {
    const wait = (r: Result) => daysBetween(TODAY, nextDay(on('lc1', TODAY, r)));
    expect(wait('failed')).toBe(1);
    expect(wait('failed')).toBeLessThanOrEqual(wait('hinted'));
    expect(wait('hinted')).toBeLessThan(wait('solved'));
  });
  it('每次都準時做出來，間隔會越拉越長', () => {
    const history = [on('lc1', '2026-01-01')];
    const gaps: number[] = [];
    for (let i = 0; i < 5; i++) {
      const day = nextDay(...history);
      gaps.push(daysBetween(localDay(history.at(-1)!.at), day));
      history.push(on('lc1', day));
    }
    expect(gaps).toEqual([...gaps].sort((a, b) => a - b));
    expect(gaps[4]).toBeGreaterThan(gaps[0] * 5);
  });
  it('任何作答歷史都會排在最後一次作答之後的 1 到 365 天內', async () => {
    await fc.assert(
      fc.property(
        fc.array(fc.tuple(fc.integer({ min: 0, max: 900 }), fc.constantFrom<Result>('solved', 'hinted', 'failed')), { minLength: 1, maxLength: 12 }),
        (history) => {
          const list = history.map(([offset, result]) => on('lc1', shiftDay('2024-01-01', offset), result));
          const last = [...records(...list).values()][0].last;
          const gap = daysBetween(localDay(last.at), nextDay(...list));
          expect(gap).toBeGreaterThanOrEqual(1);
          expect(gap).toBeLessThanOrEqual(365);
        }
      )
    );
  });
  it('臺灣清晨作答也以當天計算', () => {
    expect(nextDay(on('lc1', TODAY, 'failed', '00:30'))).toBe('2026-12-27');
  });
  it('沒寫出來的優先，舊版轉換的最後', () => {
    const r = records(
      importedAttempt('lc3', '2025-01-01T00:00:00Z'), importedAttempt('lc4'),
      on('lc1', '2026-10-01', 'solved'), on('lc2', '2026-12-20', 'failed'), on('lc5', TODAY, 'solved')
    );
    expect(dueReviews(r, TODAY).map((d) => d.problemId)).toEqual(['lc2', 'lc1', 'lc4', 'lc3']);
  });
});

describe('今日清單', () => {
  const old = Array.from({ length: 10 }, (_, i) => on(`lc${i + 100}`, '2026-06-01'));

  it('第一次使用：只有新題', () => {
    expect(planToday(new Map(), ['lc1', 'lc2', 'lc3'], TODAY)).toEqual({ reviews: [], fresh: ['lc1', 'lc2'], done: [], moreReviews: false });
  });
  it('逾期再多，每天也只列固定份量', () => {
    const plan = planToday(records(...old), ['lc100', 'lc1', 'lc1', 'lc2', 'lc3'], TODAY);
    expect(plan.reviews).toHaveLength(DAILY_REVIEWS);
    expect(plan.fresh).toEqual(['lc1', 'lc2']);
    expect(plan.moreReviews).toBe(true);
  });
  it('做完一題就少一題，不會自動補上新的', () => {
    const before = planToday(records(...old), ['lc1', 'lc2', 'lc3'], TODAY);
    const after = planToday(records(...old, on(before.reviews[0], TODAY), on('lc1', TODAY)), ['lc1', 'lc2', 'lc3'], TODAY);
    expect(after.reviews).toEqual(before.reviews.slice(1));
    expect(after.fresh).toEqual(['lc2']);
    expect(after.done).toEqual([before.reviews[0], 'lc1'].sort());
  });
  it('可以再要一些', () => {
    const plan = planToday(records(...old), ['lc1', 'lc2', 'lc3', 'lc4'], TODAY, 1);
    expect([plan.reviews.length, plan.fresh.length]).toEqual([DAILY_REVIEWS * 2, DAILY_NEW * 2]);
  });
  it('同一天重做多次只算一題', () => {
    expect(planToday(records(on('lc1', TODAY, 'failed', '09:00'), on('lc1', TODAY, 'solved', '10:00')), [], TODAY).done).toEqual(['lc1']);
  });
});
