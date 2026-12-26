import { describe, expect, it } from 'vitest';
import { lastDays, localDay, shiftDay, streaks } from '@/lib/dates';

// 測試固定在臺灣時區執行（見 vitest.config.mts）
const now = new Date('2026-12-26T10:00:00+08:00');

describe('日期以使用者時區計算', () => {
  it('臺灣早上 8 點前完成的題目算當天，不是前一天', () => {
    expect(localDay('2026-12-25T23:30:00Z')).toBe('2026-12-26');
  });
  it('可跨月、跨年', () => {
    expect(shiftDay('2026-01-01', -1)).toBe('2025-12-31');
    expect(shiftDay('2028-02-28', 1)).toBe('2028-02-29');
  });
  it('最近 7 天包含今天', () => {
    expect(lastDays(7, now)).toEqual(['2026-12-20', '2026-12-21', '2026-12-22', '2026-12-23', '2026-12-24', '2026-12-25', '2026-12-26']);
  });
});

describe('streaks', () => {
  const at = (day: string) => `${day}T07:00:00+08:00`;
  it('沒有紀錄', () => expect(streaks([], now)).toEqual({ current: 0, longest: 0 }));
  it('同一天做很多題只算一天', () => {
    expect(streaks([at('2026-12-26'), at('2026-12-26')], now)).toEqual({ current: 1, longest: 1 });
  });
  it('今天還沒做題時保留到昨天為止的紀錄', () => {
    expect(streaks([at('2026-12-24'), at('2026-12-25')], now).current).toBe(2);
  });
  it('中斷兩天就歸零，但保留最長紀錄', () => {
    expect(streaks(['2026-12-20', '2026-12-21', '2026-12-22', '2026-12-24'].map(at), now)).toEqual({ current: 0, longest: 3 });
  });
});
