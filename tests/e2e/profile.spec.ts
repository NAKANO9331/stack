/** 公開歷程：真的 PostgreSQL 與 NextAuth session */
import { randomUUID } from 'node:crypto';
import { expect, test } from '@playwright/test';
import { Pool } from 'pg';
import { asGuest, collectErrors } from './helpers';

const connectionString = process.env.TEST_DATABASE_URL;
test.skip(!connectionString, '需要 TEST_DATABASE_URL');

const db = new Pool({ connectionString });
const userId = 'e2e-profile';
const removeUser = () => db.query(`DELETE FROM "User" WHERE id = $1`, [userId]);
test.beforeEach(removeUser);
test.afterAll(async () => {
  await removeUser();
  await db.end();
});

test('開啟後任何人都看得到，停止後立即消失', async ({ page, context, browser }) => {
  await db.query(`INSERT INTO "User" (id, email, name, "updatedAt") VALUES ($1, 'e2e-profile@example.com', '私人姓名', now())`, [userId]);
  await db.query(`INSERT INTO "Session" (id, "sessionToken", "userId", expires) VALUES ($1, $1, $2, now() + interval '1 day')`, [randomUUID(), userId]);
  const token = (await db.query(`SELECT "sessionToken" AS t FROM "Session" WHERE "userId" = $1`, [userId])).rows[0].t;
  await context.addCookies([{ name: 'next-auth.session-token', value: token, domain: 'localhost', path: '/' }]);
  for (const [id, problem, result] of [['a', 'lc1456', 'solved'], ['b', 'lc51', 'hinted'], ['c', 'lc643', 'failed']])
    await db.query(`INSERT INTO "Attempt" ("userId", id, "problemId", result, at, "syncedAt") VALUES ($1, $2, $3, $4::"AttemptResult", now(), now())`, [userId, id, problem, result]);
  await db.query(`INSERT INTO "Note" ("userId", "problemId", text, "updatedAt", "syncedAt") VALUES ($1, 'lc1456', '私人筆記', now(), now())`, [userId]);

  const errors = collectErrors(page);
  await page.goto('/today');
  await page.getByRole('button', { name: '帳號選單' }).click();
  await page.getByRole('menuitem', { name: '公開歷程' }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel('網址名稱').fill('不行');
  await dialog.getByRole('button', { name: '公開', exact: true }).click();
  await expect(dialog.getByRole('alert')).toContainText('只能使用英文字母');
  await dialog.getByLabel('網址名稱').fill('E2E-Profile');
  await dialog.getByRole('button', { name: '公開', exact: true }).click();
  await expect(dialog.getByText('/u/e2e-profile/card.svg')).toBeVisible();
  await expect.poll(() => dialog.getByAltText('進度卡片預覽').evaluate((img: HTMLImageElement) => img.naturalWidth)).toBe(480);
  expect(errors).toEqual([]);

  const guest = await (await browser.newContext()).newPage();
  await asGuest(guest);
  const guestErrors = collectErrors(guest);
  await guest.goto('/u/e2e-profile');
  await expect(guest.getByRole('heading', { level: 1 })).toHaveText('e2e-profile 的刷題歷程');
  await expect(guest.getByRole('link', { name: 'N 皇后' })).toHaveAttribute('href', /leetcode\.com/);
  const html = (await (await guest.request.get('/u/e2e-profile')).text()) + (await (await guest.request.get('/u/e2e-profile/card.svg')).text());
  for (const secret of ['私人姓名', '私人筆記', 'e2e-profile@example.com', 'lc643', 'hinted', 'failed']) expect(html, secret).not.toContain(secret);
  expect(guestErrors).toEqual([]);

  await dialog.getByRole('button', { name: '停止公開' }).click();
  await expect(dialog.getByLabel('網址名稱')).toBeVisible();
  expect((await guest.request.get('/u/e2e-profile')).status()).toBe(404);
  expect((await guest.request.get('/u/e2e-profile/card.svg')).status()).toBe(404);
});

test('沒有登入不能開啟公開歷程', async ({ request }) => {
  expect((await request.get('/api/profile')).status()).toBe(401);
  expect((await request.put('/api/profile', { data: { handle: 'abc', timeZone: 'UTC' } })).status()).toBe(401);
  expect((await request.delete('/api/profile')).status()).toBe(401);
});
