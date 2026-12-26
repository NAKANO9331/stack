import { describe, expect, it } from 'vitest';
import { allTopicsData } from '@/data/allTopicsData';
import members from '@/data/topicMembers.json';
import { allPatterns } from '@/data/patterns';
import { buildProgress, currentTopic, summarizeTopics } from '@/features/catalog/progress';
import { importedAttempt, problemRecords } from '@/features/journal/model';
import { allProblems, topicStats } from '@/lib/progress';

const records = (...ids: [string, string?][]) =>
  problemRecords({ attempts: ids.map(([id, at]) => importedAttempt(id, at)), notes: [] });

describe('題庫與作答紀錄', () => {
  it('同一題出現在多個主題時一起完成（LC 1493 在主題 1 與 7）', () => {
    const progress = buildProgress(allTopicsData, records(['lc1493']));
    const topics = progress.filter((tp) => allProblems(tp).some((p) => p.id === 'lc1493' && p.completed)).map((tp) => tp.topicId);
    expect(topics).toEqual(expect.arrayContaining([1, 7]));
  });
  it('不載入題庫算出的主題進度，與載入題庫後一致', () => {
    const r = records(['lc1493'], ['lc704'], ['lc51']);
    const full = buildProgress(allTopicsData, r).map((tp) => {
      const { completed, total } = topicStats(tp);
      return { topicId: tp.topicId, completed, total };
    });
    expect(summarizeTopics(members, r)).toEqual(full);
  });
  it('狀態改變後不會沿用舊的章節資料', () => {
    const count = (r: ReturnType<typeof records>) => topicStats(buildProgress(allTopicsData, r)[0]).completed;
    expect([count(records()), count(records(['lc3'])), count(records())]).toEqual([0, 1, 0]);
  });
  it('目前主題跟著最近作答的題目走', () => {
    expect(currentTopic(members, records())).toBe(1);
    expect(currentTopic(members, records(['lc34', '2026-01-03T00:00:00Z'], ['lc35', '2026-01-02T00:00:00Z'], ['lc704', '2026-01-01T00:00:00Z']))).toBe(2);
    expect(currentTopic(members, records(['custom', '2026-01-02T00:00:00Z']))).toBe(1);
  });
  it('課程裡的每一題都在題庫中', () => {
    const known = new Set(Object.values(members).flat());
    expect(allPatterns.flatMap((p) => p.problems.map((x) => x.number)).filter((n) => !known.has(n))).toEqual([]);
  });
});
