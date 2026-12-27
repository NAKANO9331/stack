/**
 * 對真的 PostgreSQL 測試雲端同步。需要 TEST_DATABASE_URL，並已執行 prisma db push。
 * 只操作自己建立的測試帳號。
 */
import { PrismaPg } from '@prisma/adapter-pg';
import { afterAll, beforeEach, describe, expect, it } from 'vitest';
import { importedAttempt, type Attempt } from '@/features/journal/model';
import { syncJournal } from '@/features/journal/server';
import { getProfile, publicStatsOf, publish, unpublish } from '@/features/profile/server';
import { PrismaClient } from '@/generated/prisma/client';

const url = process.env.TEST_DATABASE_URL;
if (!url) throw new Error('請設定 TEST_DATABASE_URL');
const db = new PrismaClient({ adapter: new PrismaPg({ connectionString: url }) });
const users = ['db-test-1', 'db-test-2'];
const at = '2026-12-01T00:00:00.000Z';
const minute = (n: number) => new Date(Date.UTC(2026, 11, 26, 0, n));
const attempt = (id: string, change: Partial<Attempt> = {}): Attempt => ({ id, problemId: 'lc1', result: 'solved', at, voided: false, ...change });
const sync = (user: string, n: number, cursor: string | null, attempts: Attempt[] = [], notes: { problemId: string; text: string; updatedAt: string }[] = []) =>
  syncJournal(db, user, { cursor, attempts, notes }, minute(n));

beforeEach(async () => {
  await db.user.deleteMany({ where: { id: { in: users } } });
  await db.user.createMany({ data: users.map((id) => ({ id, email: `${id}@example.com` })) });
});
afterAll(async () => {
  await db.user.deleteMany({ where: { id: { in: users } } });
  await db.$disconnect();
});

it('一台裝置送出，另一台取回；重送不會重複', async () => {
  await sync(users[0], 0, null, [attempt('a'), attempt('b', { result: 'failed' })]);
  await sync(users[0], 1, null, [attempt('a')]);
  const other = await sync(users[0], 2, null);
  expect(other.attempts.toSorted((x, y) => x.id.localeCompare(y.id))).toEqual([attempt('a'), attempt('b', { result: 'failed' })]);
});

it('只取回上次之後的變動，並保留重疊時間', async () => {
  const first = await sync(users[0], 0, null, [attempt('a')]);
  await sync(users[0], 10, first.cursor, [attempt('b')]);
  const ids = async (cursor: string) => (await sync(users[0], 30, cursor)).attempts.map((a) => a.id);
  expect(await ids(minute(11).toISOString())).toEqual(['b']);
  expect(await ids(minute(20).toISOString())).toEqual([]);
});

it('取消會傳到其他裝置，而且不會被舊資料復活', async () => {
  await sync(users[0], 0, null, [attempt('a')]);
  await sync(users[0], 10, null, [attempt('a', { voided: true })]);
  await sync(users[0], 20, null, [attempt('a')]);
  expect((await sync(users[0], 30, minute(10).toISOString())).attempts).toEqual([attempt('a', { voided: true })]);
});

it('筆記以較晚修改的為準，與送達順序無關', async () => {
  const note = (text: string, n: number) => ({ problemId: 'lc1', text, updatedAt: minute(n).toISOString() });
  await sync(users[0], 0, null, [], [note('新', 5)]);
  const result = await sync(users[0], 1, null, [], [note('舊', 1)]);
  expect(result.notes).toEqual([note('新', 5)]);
});

it('使用者之間完全隔離，即使 id 相同', async () => {
  await sync(users[0], 0, null, [attempt('same')]);
  await sync(users[1], 1, null, [attempt('same', { voided: true, problemId: 'lc2' })]);
  expect((await sync(users[0], 2, null)).attempts).toEqual([attempt('same')]);
});

it('第一次同步時轉換舊版進度，重複執行不會多出紀錄，也不更動舊資料', async () => {
  const progressData = { topicId: 1, problems: [], chapters: [{ subsections: [{ problems: [{ id: 'lc704', number: '704', completed: true, completedAt: at }, { id: 'lc1', number: '1', completed: false }] }] }] };
  await db.userProgress.create({ data: { userId: users[0], topicId: '1', progressData } });
  const before = await db.userProgress.findMany({ where: { userId: users[0] } });
  await sync(users[0], 0, null);
  expect((await sync(users[0], 1, null)).attempts).toEqual([importedAttempt('lc704', at)]);
  expect(await db.userProgress.findMany({ where: { userId: users[0] } })).toEqual(before);
});

it('兩台裝置同時送出同一筆與不同筆，都不會出錯或遺失', async () => {
  await Promise.all(Array.from({ length: 10 }, (_, i) => sync(users[0], 0, null, [attempt('shared'), attempt(`own-${i}`)])));
  expect((await sync(users[0], 1, null)).attempts).toHaveLength(11);
});

describe('公開歷程', () => {
  const data = { handle: 'db-test', timeZone: 'Asia/Taipei' };
  beforeEach(() => {
    process.env.DATABASE_URL ??= url;
  });

  it('公開後才查得到，停止後就查不到；作廢與沒寫出來的不計入', async () => {
    await sync(users[0], 0, null, [attempt('a'), attempt('b', { problemId: 'lc2', result: 'failed' }), attempt('c', { problemId: 'lc3', voided: true })]);
    expect(await publicStatsOf(db, 'db-test')).toBeNull();
    expect(await publish(db, users[0], data)).toBe(true);
    expect(await publicStatsOf(db, 'DB-Test')).toMatchObject({ completed: 1, reviews: 0 });
    await unpublish(db, users[0]);
    expect(await publicStatsOf(db, 'db-test')).toBeNull();
  });

  it('名稱不能重複；同一個人可以更換', async () => {
    await publish(db, users[0], data);
    expect(await publish(db, users[1], data)).toBe(false);
    expect(await publish(db, users[0], { ...data, handle: 'db-test-new' })).toBe(true);
    expect(await publish(db, users[1], data)).toBe(true);
    expect((await getProfile(db, users[0]))?.handle).toBe('db-test-new');
  });
});
