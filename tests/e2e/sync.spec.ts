/** 雲端同步：真的 PostgreSQL、真的 NextAuth session，用兩個瀏覽器代表兩台裝置 */
import { randomUUID } from 'node:crypto';
import { expect, test, type Browser, type Page } from '@playwright/test';
import { Pool } from 'pg';
import { mark, openTopic } from './helpers';

const connectionString = process.env.TEST_DATABASE_URL;
test.skip(!connectionString, '需要 TEST_DATABASE_URL');
test.describe.configure({ mode: 'serial' });

const db = new Pool({ connectionString });
const userId = 'e2e-user';
const removeUsers = () => db.query(`DELETE FROM "User" WHERE id IN ($1, 'e2e-other')`, [userId]);
const addUser = (id: string, email: string) => db.query(`INSERT INTO "User" (id, email, "updatedAt") VALUES ($1, $2, now())`, [id, email]);

test.beforeEach(async () => {
  await removeUsers();
  await addUser(userId, 'e2e@example.com');
});
test.afterAll(async () => {
  await removeUsers();
  await db.end();
});

async function device(browser: Browser, user: string | null = userId): Promise<Page> {
  const context = await browser.newContext({ serviceWorkers: 'block' });
  if (user) {
    const sessionToken = randomUUID();
    await db.query(`INSERT INTO "Session" (id, "sessionToken", "userId", expires) VALUES ($1, $1, $2, now() + interval '1 day')`, [sessionToken, user]);
    await context.addCookies([{ name: 'next-auth.session-token', value: sessionToken, domain: 'localhost', path: '/' }]);
  }
  return context.newPage();
}
const saved = async (): Promise<{ problemId: string; voided: boolean }[]> =>
  (await db.query(`SELECT "problemId", voided FROM "Attempt" WHERE "userId" = $1 ORDER BY at`, [userId])).rows;

test('一台打卡，另一台看得到；取消也會同步', async ({ browser }) => {
  const [laptop, phone] = [await device(browser), await device(browser)];
  await openTopic(laptop, 1);
  await mark(laptop, 'lc1456').click();
  await expect.poll(async () => (await saved()).length).toBe(1);

  await openTopic(phone, 1);
  await expect(mark(phone, 'lc1456')).toHaveAccessibleName(/自己寫出來/);
  await mark(phone, 'lc1456').click();
  await phone.getByRole('menuitem', { name: '移除最近一次紀錄' }).click();
  await expect.poll(async () => (await saved())[0].voided).toBe(true);

  await laptop.reload();
  await expect(mark(laptop, 'lc1456')).toHaveAccessibleName(/標記為完成/);
});

test('兩台離線時各自打卡，連線後自動合併，不需要選擇保留哪一邊', async ({ browser }) => {
  const [laptop, phone] = [await device(browser), await device(browser)];
  await Promise.all([openTopic(laptop, 1), openTopic(phone, 1)]);
  await laptop.context().setOffline(true);
  await phone.context().setOffline(true);
  await mark(laptop, 'lc1456').click();
  await mark(phone, 'lc643').click();
  await laptop.context().setOffline(false);
  await phone.context().setOffline(false);
  await expect.poll(async () => (await saved()).map((a) => a.problemId).sort()).toEqual(['lc1456', 'lc643']);
  for (const page of [laptop, phone]) {
    await page.reload();
    await expect(mark(page, 'lc1456')).toHaveAccessibleName(/自己寫出來/);
    await expect(mark(page, 'lc643')).toHaveAccessibleName(/自己寫出來/);
    await expect(page.getByRole('dialog')).toHaveCount(0);
  }
});

test('雲端的舊版進度在第一次登入時轉換', async ({ browser }) => {
  const progress = { topicId: 1, problems: [], chapters: [{ subsections: [{ problems: [{ id: 'lc1456', number: '1456', completed: true, completedAt: '2026-01-01T00:00:00Z' }] }] }] };
  await db.query(`INSERT INTO "UserProgress" (id, "userId", "topicId", "progressData", "updatedAt") VALUES ('e2e-old', $1, '1', $2, now())`, [userId, progress]);
  const page = await device(browser);
  await openTopic(page, 1);
  await expect(mark(page, 'lc1456')).toHaveAccessibleName(/自己寫出來/);
});

test('沒有登入或沒有權限的帳號不能同步，但仍可在本機使用', async ({ browser }) => {
  await addUser('e2e-other', 'other@example.com');
  for (const [user, status] of [[null, 401], ['e2e-other', 403]] as const) {
    const page = await device(browser, user);
    await openTopic(page, 1);
    const response = await page.evaluate(() =>
      fetch('/api/journal', { method: 'POST', body: JSON.stringify({ cursor: null, attempts: [], notes: [] }) }).then((r) => r.status)
    );
    expect(response).toBe(status);
    await mark(page, 'lc1456').click();
    await expect(mark(page, 'lc1456')).toHaveAccessibleName(/自己寫出來/);
  }
  expect(await saved()).toEqual([]);
});

test('格式錯誤的請求會被拒絕', async ({ browser }) => {
  const page = await device(browser);
  await page.goto('/robots.txt');
  const send = (body: string) => page.evaluate((b) => fetch('/api/journal', { method: 'POST', body: b }).then((r) => r.status), body);
  expect(await send('{')).toBe(400);
  expect(await send(JSON.stringify({ cursor: null, attempts: [{ id: 'x' }], notes: [] }))).toBe(400);
  expect(await send(JSON.stringify({ cursor: null, attempts: [], notes: [{ problemId: 'lc1', text: 'x'.repeat(3000), updatedAt: '2026-01-01T00:00:00Z' }] }))).toBe(400);
});
