import { expect, test } from '@playwright/test';
import { asGuest, collectErrors, mark, openTopic, row } from './helpers';

const FIRST = 'lc1456';

test.beforeEach(({ page }) => asGuest(page));

test('首頁不下載題庫，點進刷題才載入 @mobile', async ({ page }) => {
  const errors = collectErrors(page);
  let catalogLoaded = false;
  page.on('response', async (res) => {
    if (!res.url().includes('/_next/static/') || !res.url().endsWith('.js')) return;
    const body = await res.text().catch(() => '');
    if (body.includes('lc1456')) catalogLoaded = true;
  });
  await page.goto('/');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(/Stack/);
  await page.waitForLoadState('networkidle');
  expect(catalogLoaded).toBe(false);

  await page.getByRole('navigation', { name: '主選單' }).getByRole('button', { name: '刷題' }).click();
  await expect(row(page, FIRST)).toBeVisible();
  expect(catalogLoaded).toBe(true);
  expect(errors).toEqual([]);
});

test('按一下就記錄，重新整理仍保留 @mobile', async ({ page }) => {
  await openTopic(page, 1);
  await mark(page, FIRST).click();
  await expect(page.getByRole('status')).toContainText('自己寫出來');
  await page.reload();
  await expect(mark(page, FIRST)).toHaveAccessibleName(/自己寫出來/);
  await page.goto('/?tab=dashboard');
  await expect(page.getByRole('radio', { name: /^全部/ })).toContainText('1/2369');
});

test('提示列可以更正結果、復原', async ({ page }) => {
  await openTopic(page, 1);
  await mark(page, FIRST).click();
  await page.getByRole('button', { name: '改成沒寫出來' }).click();
  await expect(mark(page, FIRST)).toHaveAccessibleName(/沒寫出來/);
  await page.getByRole('button', { name: '復原' }).click();
  await expect(mark(page, FIRST)).toHaveAccessibleName(/標記為完成/);
});

test('點開 LeetCode 後，回來時直接詢問結果 @mobile', async ({ page, context }) => {
  await context.route('https://leetcode.com/**', (route) => route.fulfill({ body: 'LeetCode' }));
  await openTopic(page, 1);
  const popup = page.waitForEvent('popup');
  await row(page, FIRST).getByRole('link').click();
  expect((await popup).url()).toContain('leetcode.com/problems/');
  await row(page, FIRST).getByRole('button', { name: '看了提示' }).click();
  await expect(mark(page, FIRST)).toHaveAccessibleName(/看了提示/);
  await expect(row(page, FIRST).getByRole('group')).toHaveCount(0);
});

test('可以寫筆記並在題目旁打開', async ({ page }) => {
  await openTopic(page, 1);
  await mark(page, FIRST).click();
  await page.getByRole('button', { name: '寫筆記' }).click();
  await page.getByLabel('筆記', { exact: true }).fill('右端進、左端出');
  await page.getByRole('button', { name: '儲存' }).click();
  await page.reload();
  await row(page, FIRST).getByRole('button', { name: '筆記' }).click();
  await expect(row(page, FIRST)).toContainText('右端進、左端出');
});

test('同一題在另一個主題也會一起完成', async ({ page }) => {
  await openTopic(page, 1);
  await mark(page, 'lc1493').click();
  await openTopic(page, 7);
  await expect(mark(page, 'lc1493')).toHaveAccessibleName(/自己寫出來/);
});

test('舊版的打勾會自動轉換', async ({ page }) => {
  await page.addInitScript(() =>
    localStorage.setItem('leetcode-tracker-progress-v4', JSON.stringify({ version: 4, topics: { 1: { done: { lc1456: '2026-01-02T00:00:00Z' }, extra: [] } } }))
  );
  await openTopic(page, 1);
  await expect(mark(page, FIRST)).toHaveAccessibleName(/自己寫出來/);
});

test('臺灣清晨完成的題目算在當天', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-12-26T07:30:00+08:00'));
  await openTopic(page, 1);
  await mark(page, FIRST).click();
  await page.goto('/today');
  await expect(page.getByText('已完成 1 題')).toBeVisible();
  await page.goto('/?tab=analytics');
  await expect(page.getByText('目前連續').locator('..')).toContainText('1');
});

test('篩選難度與題單', async ({ page }) => {
  await openTopic(page, 1);
  const count = () => page.locator('[id^="problem-lc"]').count();
  const all = await count();
  await page.getByRole('button', { name: '困難' }).click();
  await expect.poll(count).toBeLessThan(all);
  const hard = await count();
  await page.getByRole('button', { name: '篩選', exact: true }).click();
  await page.getByRole('menuitemcheckbox', { name: /熱題 100/ }).click();
  await page.keyboard.press('Escape');
  await expect.poll(count).toBeLessThan(hard);
  await page.getByRole('button', { name: '清除' }).click();
  await expect.poll(count).toBe(all);
});

test('搜尋題號可直接跳到題目', async ({ page }) => {
  await openTopic(page, 1);
  await page.keyboard.press('Control+k');
  await page.getByPlaceholder(/搜尋文章或題目/).fill('51');
  await page.getByText('N 皇后', { exact: true }).first().click();
  await expect(page).toHaveURL(/tab=11/);
  await expect(row(page, 'lc51')).toBeInViewport();
});
