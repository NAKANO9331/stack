import { describe, expect, it } from 'vitest';
import { applyProgress, completedProblems, decideSync, fingerprint, topicStats } from '@/lib/progress';
import type { Problem, TopicProgress } from '@/types';

const problem = (id: string, over: Partial<Problem> = {}): Problem => ({
  id, topicId: 1, chapterId: 'c', subsectionId: 's', number: id.replace(/\D/g, ''),
  title: id, url: '', completed: false, ...over,
});
const topic = (...problems: Problem[]): TopicProgress => ({
  topicId: 1, problems: [], chapters: [{ id: 'c', title: 'C', subsections: [{ id: 's', title: 'S', problems }] }],
});
const done = (id: string, completedAt = '2026-01-01T00:00:00Z', over: Partial<Problem> = {}) =>
  problem(id, { completed: true, completedAt, ...over });
const doneIds = (tp: TopicProgress) => completedProblems(tp).map((p) => p.id).sort();

describe('topicStats', () => {
  it('同一題出現在多個章節只算一次，任一處完成就算完成', () => {
    expect(topicStats(topic(problem('lc1'), done('lc1'), problem('lc2')))).toEqual({ completed: 1, total: 2, percentage: 50 });
  });
  it('沒有資料時不會除以零', () => {
    expect(topicStats(undefined).percentage).toBe(0);
    expect(topicStats(topic()).percentage).toBe(0);
  });
});

describe('fingerprint', () => {
  it('與題目順序、重複出現無關', () => {
    expect(fingerprint(topic(done('lc2'), done('lc1'), done('lc1')))).toBe(fingerprint(topic(done('lc1'), done('lc2'))));
  });
});

describe('applyProgress', () => {
  const base = topic(done('lc1', 'local'), problem('lc2'), problem('lc3'));
  const cloud = topic(done('lc1', 'cloud'), done('lc2', 'cloud'));

  it('union 保留兩邊的完成狀態，本地已有的完成日期優先', () => {
    const merged = applyProgress(topic(...completedProblems(base), problem('lc2'), done('lc3')), cloud, 'union');
    expect(doneIds(merged)).toEqual(['lc1', 'lc2', 'lc3']);
    expect(completedProblems(merged).find((p) => p.id === 'lc1')?.completedAt).toBe('local');
  });
  it('replace 完全採用來源，來源沒完成的會取消', () => {
    const merged = applyProgress(topic(done('lc3')), topic(problem('lc3')), 'replace');
    expect(doneIds(merged)).toEqual([]);
    expect(merged.chapters[0].subsections[0].problems[0].completedAt).toBeUndefined();
  });
  it('重複合併結果不變', () => {
    const once = applyProgress(base, cloud, 'union');
    expect(applyProgress(once, cloud, 'union')).toEqual(once);
  });
  it('題庫新增題目後，舊進度不會遺失', () => {
    expect(doneIds(applyProgress(topic(problem('lc1'), problem('lc217')), topic(done('lc1')), 'replace'))).toEqual(['lc1']);
  });
  it('舊版資料 id 不同時改用題號對應', () => {
    expect(doneIds(applyProgress(topic(problem('lc1')), topic(done('old-a', 'x', { number: '1' })), 'union'))).toEqual(['lc1']);
  });
  it('自訂題目會保留，且不會改動傳入的資料', () => {
    const b = topic(problem('lc1'));
    const merged = applyProgress(b, topic(done('custom', 'x', { number: 'A1' })), 'replace');
    expect(doneIds(merged)).toEqual(['custom']);
    expect(b).toEqual(topic(problem('lc1')));
  });
});

describe('decideSync', () => {
  const base = { fp: 'a', updatedAt: 't1' };
  it.each([
    ['兩邊都沒有資料', { localFp: '' }, 'skip'],
    ['只有本地', { localFp: 'a' }, 'push'],
    ['本地屬於別的帳號，不可自動上傳', { localFp: 'a', foreign: true }, 'conflict'],
    ['內容相同', { localFp: 'a', cloud: { fp: 'a', updatedAt: 't9' } }, 'same'],
    ['只有雲端變動', { localFp: 'a', cloud: { fp: 'b', updatedAt: 't2' }, base }, 'pull'],
    ['只有本地變動', { localFp: 'b', cloud: { fp: 'a', updatedAt: 't1' }, base }, 'push'],
    ['兩邊都變動', { localFp: 'b', cloud: { fp: 'c', updatedAt: 't2' }, base }, 'conflict'],
    ['新裝置第一次登入', { localFp: '', cloud: { fp: 'a', updatedAt: 't1' } }, 'pull'],
    ['沒有同步紀錄且兩邊不同', { localFp: 'a', cloud: { fp: 'b', updatedAt: 't1' } }, 'conflict'],
  ] as const)('%s', (_name, args, expected) => {
    expect(decideSync(args)).toBe(expected);
  });
});
