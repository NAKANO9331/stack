import * as fc from 'fast-check';
import { describe, expect, it } from 'vitest';
import { fromProgressV4, fromTopicProgress } from '@/features/journal/legacy';
import { UNKNOWN_AT, emptyJournal, importedAttempt, mergeJournals, problemRecords, type Attempt, type Journal } from '@/features/journal/model';

const T = (n: number) => new Date(Date.UTC(2026, 0, 1) + n * 3_600_000).toISOString();
const attempt = (id: string, problemId: string, result: Attempt['result'], at: number, voided = false): Attempt => ({
  id, problemId, result, at: T(at), voided,
});

// 刻意只用很少的 id 與時間，讓衝突頻繁發生
const attempts = fc.array(
  fc.record({
    id: fc.constantFrom('a', 'b', 'c', 'import:lc1'),
    problemId: fc.constantFrom('lc1', 'lc2'),
    result: fc.constantFrom('solved', 'hinted', 'failed') as fc.Arbitrary<Attempt['result']>,
    at: fc.constantFrom(UNKNOWN_AT, T(1), T(2), T(3)),
    voided: fc.boolean(),
  }),
  { maxLength: 8 }
);
const notes = fc.array(
  fc.record({ problemId: fc.constantFrom('lc1', 'lc2'), text: fc.constantFrom('', 'x', 'y'), updatedAt: fc.constantFrom(T(1), T(2)) }),
  { maxLength: 4 }
);
const journals: fc.Arbitrary<Journal> = fc.record({ attempts, notes });

describe('合併日誌', () => {
  it('不論誰先誰後、分幾次合併，結果都一樣', async () => {
    await fc.assert(
      fc.property(journals, journals, journals, (a, b, c) => {
        expect(mergeJournals(a, b)).toEqual(mergeJournals(b, a));
        expect(mergeJournals(mergeJournals(a, b), c)).toEqual(mergeJournals(a, mergeJournals(b, c)));
      }),
      { numRuns: 2000 }
    );
  });
  it('重複合併不會多出紀錄', async () => {
    await fc.assert(
      fc.property(journals, journals, (a, b) => {
        const once = mergeJournals(a, b);
        expect(mergeJournals(once, b)).toEqual(once);
        expect(mergeJournals(once, once)).toEqual(once);
      })
    );
  });
  it('任何一邊的紀錄都不會遺失，取消過的不會復活', async () => {
    await fc.assert(
      fc.property(journals, journals, (a, b) => {
        const merged = new Map(mergeJournals(a, b).attempts.map((x) => [x.id, x]));
        for (const x of [...a.attempts, ...b.attempts]) {
          expect(merged.has(x.id)).toBe(true);
          if (x.voided) expect(merged.get(x.id)!.voided).toBe(true);
        }
      })
    );
  });
  it('筆記以較晚修改的為準', () => {
    const note = (text: string, at: number): Journal => ({ attempts: [], notes: [{ problemId: 'lc1', text, updatedAt: T(at) }] });
    expect(mergeJournals(note('舊', 1), note('新', 2)).notes[0].text).toBe('新');
    expect(mergeJournals(note('', 2), note('舊', 1)).notes[0].text).toBe('');
  });
});

describe('由日誌推算題目狀態', () => {
  const record = (...list: Attempt[]) => problemRecords({ attempts: list, notes: [] }).get('lc1');

  it('沒寫出來不算完成，之後做出來才算', () => {
    expect(record(attempt('a', 'lc1', 'failed', 1))).toMatchObject({ completed: false, completedAt: undefined });
    expect(record(attempt('a', 'lc1', 'failed', 1), attempt('b', 'lc1', 'hinted', 2))).toMatchObject({ completed: true, completedAt: T(2) });
  });
  it('複習失敗不會收回完成狀態', () => {
    const r = record(attempt('a', 'lc1', 'solved', 1), attempt('b', 'lc1', 'failed', 9));
    expect(r).toMatchObject({ completed: true, completedAt: T(1), last: { result: 'failed' } });
  });
  it('取消的紀錄不算，全部取消就等於沒做過', () => {
    expect(record(attempt('a', 'lc1', 'solved', 1, true))).toBeUndefined();
  });
  it('不受紀錄排列順序影響', () => {
    const [a, b] = [attempt('a', 'lc1', 'solved', 1), attempt('b', 'lc1', 'failed', 9)];
    expect(record(b, a)).toEqual(record(a, b));
  });
});

describe('舊版進度轉換', () => {
  const v3 = [
    { topicId: 1, problems: [], chapters: [{ subsections: [{ problems: [
      { id: 'lc704', number: '704', completed: true, completedAt: '2026-01-02T00:00:00Z' },
      { id: 'lc1', number: '1', completed: false },
    ] }] }] },
    { topicId: 2, chapters: [], problems: [
      { id: 'lc704', number: 704, completed: true, completedAt: '2026-01-01T00:00:00Z' },
      { id: 'old-key', number: '15', completed: true },
      { id: 'my-problem', number: 'A1', completed: true, completedAt: 'garbage' },
    ] },
  ];
  it('只轉換已完成的，同一題取最早的時間，舊 id 改用題號', () => {
    expect(fromTopicProgress(v3).attempts).toEqual([
      importedAttempt('lc15'), importedAttempt('my-problem'), importedAttempt('lc704', '2026-01-01T00:00:00Z'),
    ]);
  });
  it('第 4 版格式', () => {
    const v4 = { version: 4, topics: { 1: { done: { lc1: '', lc704: T(5) }, extra: [] }, 2: { done: { lc704: T(3) } } } };
    expect(fromProgressV4(v4).attempts).toEqual([importedAttempt('lc1'), importedAttempt('lc704', T(3))]);
  });
  it('兩台裝置各自轉換後合併，不會重複', () => {
    const a = fromTopicProgress(v3);
    expect(mergeJournals(a, fromTopicProgress(v3))).toEqual(a);
  });
  it.each([[null], [undefined], [{}], ['x'], [[null, 3, { chapters: 'x' }]], [{ topics: null }], [{ topics: { 1: null, 2: {} } }]])(
    '損壞的資料 %j 不會出錯', (bad) => {
      expect(fromTopicProgress(bad)).toEqual(emptyJournal);
      expect(fromProgressV4(bad)).toEqual(emptyJournal);
    }
  );
});
