import { describe, expect, it } from 'vitest';
import type { Attempt, Result } from '@/features/journal/model';
import { UNKNOWN_AT } from '@/features/journal/model';
import { renderCard } from '@/features/profile/card';
import { cardMarkdown, handleSchema, publishSchema } from '@/features/profile/protocol';
import { publicStats } from '@/features/profile/stats';

const now = new Date('2026-12-26T10:00:00+08:00');
const members = { 1: [1, 2, 3], 2: [3, 4] };
let n = 0;
const attempt = (problemId: string, result: Result, at: string, voided = false): Attempt => ({ id: `a${n++}`, problemId, result, at, voided });
const stats = (attempts: Attempt[], timeZone = 'Asia/Taipei') => publicStats(attempts, members, timeZone, now);

describe('公開歷程的統計', () => {
  it('完成、複習與主題進度；同一題在兩個主題只算一題', () => {
    const s = stats([
      attempt('lc3', 'solved', '2026-12-20T02:00:00Z'),
      attempt('lc3', 'solved', '2026-12-25T02:00:00Z'),
      attempt('lc1', 'hinted', '2026-12-26T01:00:00Z'),
      attempt('lc999', 'solved', '2026-12-26T01:00:00Z'),
      attempt('lc2', 'solved', '2026-12-26T01:00:00Z', true),
    ]);
    expect(s).toMatchObject({ completed: 2, total: 4, reviews: 1, streak: { current: 2, longest: 2 } });
    expect(s.topics.slice(0, 2)).toEqual([{ topicId: 1, completed: 2, total: 3 }, { topicId: 2, completed: 1, total: 2 }]);
    expect(s.recent).toEqual([{ problemId: 'lc1', day: '2026-12-26' }, { problemId: 'lc3', day: '2026-12-20' }]);
  });

  it('沒寫出來的紀錄完全不影響公開內容，也不透露看了提示', () => {
    const at = '2026-12-24T02:00:00Z';
    const base = [attempt('lc1', 'solved', at)];
    const withFailures = [...base, attempt('lc1', 'failed', '2026-12-25T02:00:00Z'), attempt('lc2', 'failed', at)];
    expect(stats(withFailures)).toEqual(stats(base));
    expect(stats([{ ...base[0], result: 'hinted' }])).toEqual(stats(base));
  });

  it('日期依使用者的時區計算', () => {
    const a = [attempt('lc1', 'solved', '2026-12-25T17:00:00Z')];
    expect(stats(a).days.at(-1)).toEqual({ day: '2026-12-26', count: 1 });
    expect(stats(a, 'America/New_York').days.at(-1)).toEqual({ day: '2026-12-25', count: 1 });
  });

  it('沒有日期的舊紀錄算完成，但不放進熱力圖與最近完成', () => {
    const s = stats([attempt('lc1', 'solved', UNKNOWN_AT)]);
    expect(s).toMatchObject({ completed: 1, streak: { current: 0, longest: 0 }, recent: [] });
    expect(s.days.every((d) => d.count === 0)).toBe(true);
  });

  it('熱力圖從星期日開始，到今天為止', () => {
    const { days } = stats([]);
    expect(new Date(`${days[0].day}T00:00:00Z`).getUTCDay()).toBe(0);
    expect(days.at(-1)?.day).toBe('2026-12-26');
  });
});

describe('網址名稱與卡片', () => {
  it('統一成小寫，拒絕不安全的字元', () => {
    expect(handleSchema.parse(' NAKANO9331 ')).toBe('nakano9331');
    for (const bad of ['ab', '-abc', 'a--b', 'a/b', '<svg>', '中文名稱', 'x'.repeat(40)]) expect(handleSchema.safeParse(bad).success, bad).toBe(false);
    expect(publishSchema.safeParse({ handle: 'abc', timeZone: 'Mars/Base' }).success).toBe(false);
  });
  it('卡片是完整的 SVG，Markdown 連到公開頁', () => {
    const svg = renderCard('nakano9331', stats([attempt('lc1', 'solved', '2026-12-26T01:00:00Z')]));
    expect(svg).toMatch(/^<svg [\s\S]+<\/svg>$/);
    expect(svg).toContain('已完成 1 題');
    expect(cardMarkdown('https://x.app', 'abc')).toBe('[![Stack 刷題歷程](https://x.app/u/abc/card.svg)](https://x.app/u/abc)');
  });
});
