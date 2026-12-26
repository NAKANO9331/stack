import { beforeEach, describe, expect, it, vi } from 'vitest';
import { problemRecords } from '@/features/journal/model';
import { applySync, attachAccount, getState, recordAttempt, resetForTest, saveNote, voidAttempt } from '@/features/journal/store';

const storage = new Map<string, string>();
vi.stubGlobal('localStorage', {
  getItem: (k: string) => storage.get(k) ?? null,
  setItem: (k: string, v: string) => void storage.set(k, v),
});
/** 模擬重新開啟網頁 */
const reopen = () => resetForTest();
const done = () => [...problemRecords(getState()).keys()].sort();

beforeEach(() => {
  storage.clear();
  reopen();
});

describe('本地日誌', () => {
  it('紀錄與筆記在重新開啟後仍在', () => {
    recordAttempt('lc1', 'hinted');
    saveNote('lc1', '用雜湊表');
    reopen();
    expect(problemRecords(getState()).get('lc1')?.last.result).toBe('hinted');
    expect(getState().notes[0].text).toBe('用雜湊表');
  });
  it('復原後等於沒做過', () => {
    voidAttempt(recordAttempt('lc1', 'solved'));
    expect(done()).toEqual([]);
  });
  it('兩個分頁同時使用不會互相覆蓋', () => {
    recordAttempt('lc1', 'solved');
    // 另一個分頁寫入後，這個分頁還沒收到通知就又記錄了一題
    const other = JSON.parse(storage.get('stack-journal')!);
    other.attempts.push({ ...other.attempts[0], id: 'other-tab', problemId: 'lc2' });
    storage.set('stack-journal', JSON.stringify(other));
    recordAttempt('lc3', 'solved');
    expect(done()).toEqual(['lc1', 'lc2', 'lc3']);
  });
  it('第一次使用新版時轉換舊進度，舊資料保留', () => {
    const old = JSON.stringify({ version: 4, topics: { 1: { done: { lc704: '2026-01-01T00:00:00Z' }, extra: [] } } });
    storage.set('leetcode-tracker-progress-v4', old);
    storage.set('leetcode-tracker-sync', JSON.stringify({ userId: 'u1', topics: {} }));
    expect(done()).toEqual(['lc704']);
    expect(getState().owner).toBe('u1');
    expect(getState().outbox.attempts).toEqual(['import:lc704']);
    recordAttempt('lc1', 'solved');
    expect(storage.get('leetcode-tracker-progress-v4')).toBe(old);
  });
  it('儲存內容損壞時保留原始資料，不會直接消失', () => {
    storage.set('stack-journal', '{"attempts": 3}');
    expect(done()).toEqual([]);
    expect(storage.get('stack-journal:damaged')).toBe('{"attempts": 3}');
  });
});

describe('帳號', () => {
  it('登入前的紀錄會帶進帳號', () => {
    recordAttempt('lc1', 'solved');
    attachAccount('u1');
    expect(getState()).toMatchObject({ owner: 'u1', cursor: null });
    expect(getState().outbox.attempts).toHaveLength(1);
  });
  it('換帳號時資料不會混在一起，換回來還在', () => {
    attachAccount('u1');
    recordAttempt('lc1', 'solved');
    attachAccount('u2');
    expect(done()).toEqual([]);
    recordAttempt('lc2', 'solved');
    attachAccount('u1');
    expect(done()).toEqual(['lc1']);
    expect(getState().outbox.attempts).toHaveLength(1);
  });
});

describe('套用雲端回應', () => {
  const cursor = '2026-12-26T00:00:00.000Z';
  const pending = () => ({ attempts: getState().attempts, notes: getState().notes });

  it('送達後清空待送清單，並加入其他裝置的紀錄', () => {
    attachAccount('u1');
    const a = recordAttempt('lc1', 'solved');
    applySync('u1', pending(), { cursor, attempts: [{ ...a, id: 'phone', problemId: 'lc2' }], notes: [] });
    expect(done()).toEqual(['lc1', 'lc2']);
    expect(getState()).toMatchObject({ cursor, outbox: { attempts: [], notes: [] } });
  });
  it('送出期間又改動的項目仍會再送一次', () => {
    attachAccount('u1');
    const a = recordAttempt('lc1', 'solved');
    saveNote('lc1', '舊');
    const sent = pending();
    voidAttempt(a);
    vi.useFakeTimers({ now: Date.now() + 1000 });
    saveNote('lc1', '新');
    vi.useRealTimers();
    applySync('u1', sent, { cursor, attempts: sent.attempts, notes: sent.notes });
    expect(getState().outbox).toEqual({ attempts: [a.id], notes: ['lc1'] });
    expect(done()).toEqual([]);
    expect(getState().notes[0].text).toBe('新');
  });
  it('等待期間換了帳號，忽略前一個帳號的回應', () => {
    attachAccount('u1');
    const a = recordAttempt('lc1', 'solved');
    const sent = pending();
    attachAccount('u2');
    applySync('u1', sent, { cursor, attempts: [a], notes: [] });
    expect(getState()).toMatchObject({ owner: 'u2', cursor: null, attempts: [] });
  });
});
