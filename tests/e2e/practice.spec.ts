import { expect, test } from '@playwright/test';
import { asGuest, checkbox, collectErrors, openTopic } from './helpers';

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
  await expect(checkbox(page, '定長子字串中母音的最大數目')).toBeVisible();
  expect(catalogLoaded).toBe(true);
  expect(errors).toEqual([]);
});

test('勾選後重新整理仍保留，進度頁同步更新 @mobile', async ({ page }) => {
  await openTopic(page, 1);
  await checkbox(page, '定長子字串中母音的最大數目').check();
  await page.reload();
  await expect(checkbox(page, '定長子字串中母音的最大數目')).toBeChecked();

  const errors = collectErrors(page);
  await page.goto('/?tab=analytics');
  await expect(page.getByRole('heading', { name: '完成趨勢' })).toBeVisible();
  await expect(page.getByText('目前連續').locator('..')).toContainText('1');
  expect(errors).toEqual([]);
});

test('臺灣清晨完成的題目算在當天', async ({ page }) => {
  await page.clock.setFixedTime(new Date('2026-12-26T07:30:00+08:00'));
  await openTopic(page, 1);
  await checkbox(page, '定長子字串中母音的最大數目').check();
  await expect(page.getByText('12/26').first()).toBeVisible();
  await page.goto('/?tab=analytics');
  await expect(page.getByText('12/26').first()).toBeVisible();
  await expect(page.getByText('目前連續').locator('..')).toContainText('1');
});

test('難度篩選只留下該難度的題目', async ({ page }) => {
  await openTopic(page, 1);
  const before = await page.getByRole('checkbox', { name: /標記為已完成/ }).count();
  await page.getByRole('button', { name: /困難/ }).first().click();
  await expect.poll(() => page.getByRole('checkbox', { name: /標記為已完成/ }).count()).toBeLessThan(before);
  await expect(page.locator('[id^="problem-"]').getByTitle('LeetCode 難度：簡單')).toHaveCount(0);
});

test('搜尋題號可直接跳到題目', async ({ page }) => {
  await openTopic(page, 1);
  await page.keyboard.press('Control+k');
  await page.getByPlaceholder(/搜尋文章或題目/).fill('51');
  await expect(page.getByText('N 皇后', { exact: true }).first()).toBeVisible();
  await page.getByText('N 皇后', { exact: true }).first().click();
  await expect(page).toHaveURL(/tab=11/);
  await expect(page.locator('#problem-lc51').first()).toBeInViewport();
});
