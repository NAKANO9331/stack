import { expect, test } from '@playwright/test';
import { asGuest, collectErrors, mark, row, seedAttempts } from './helpers';

test.beforeEach(({ page }) => asGuest(page));

test('第一次使用：直接列出新題 @mobile', async ({ page }) => {
  const errors = collectErrors(page);
  await page.goto('/');
  await page.getByRole('navigation', { name: '主選單' }).getByRole('button', { name: '今日' }).click();
  await expect(page).toHaveURL(/\/today$/);
  await expect(page.getByText('還有 2 題')).toBeVisible();
  await expect(page.getByRole('region', { name: '複習' })).toHaveCount(0);
  await expect(page.getByRole('region', { name: '新題' }).getByRole('listitem')).toHaveCount(2);
  expect(errors).toEqual([]);
});

test('到期的複習優先，沒寫出來的排最前面，做完移到下方', async ({ page }) => {
  await seedAttempts(page, [
    { problemId: 'lc643', result: 'solved', daysAgo: 100 },
    { problemId: 'lc1343', result: 'failed', daysAgo: 5 },
    { problemId: 'lc2090', result: 'solved', daysAgo: 0 },
  ]);
  await page.goto('/today');
  const reviews = page.getByRole('region', { name: '複習' }).getByRole('listitem');
  await expect(reviews).toHaveCount(2);
  await expect(reviews.first()).toHaveId('problem-lc1343');

  await mark(page, 'lc1343').click();
  await expect(reviews).toHaveCount(1);
  await expect(page.getByRole('region', { name: '今天完成' }).locator('#problem-lc1343')).toBeVisible();
});

test('複習時先藏起筆記', async ({ page }) => {
  await seedAttempts(page, [{ problemId: 'lc643', result: 'failed', daysAgo: 5 }], [{ problemId: 'lc643', text: '只維護總和' }]);
  await page.goto('/today');
  await expect(row(page, 'lc643')).not.toContainText('只維護總和');
  await row(page, 'lc643').getByRole('button', { name: '看筆記' }).click();
  await expect(row(page, 'lc643')).toContainText('只維護總和');
});

test('舊紀錄再多也只列固定份量，做完可以再要', async ({ page }) => {
  await seedAttempts(page, ['643', '1343', '2090', '2379', '2841', '2461'].map((n) => ({ problemId: `lc${n}`, result: 'solved', daysAgo: 90 })));
  await page.goto('/today');
  await expect(page.getByText('還有 5 題')).toBeVisible();
  for (let left = 5; left > 0; left--) {
    const open = page.getByRole('region', { name: /^(複習|新題)$/ }).getByRole('listitem').filter({ has: page.getByRole('link') }).first();
    await open.getByRole('button').first().click();
    await expect(page.getByText(left > 1 ? `還有 ${left - 1} 題` : '今天的份量完成了')).toBeVisible();
  }
  await page.getByRole('button', { name: '再來幾題' }).click();
  await expect(page.getByText('還有 5 題')).toBeVisible();
});

test('可以換新題的主題，重新整理後仍記得', async ({ page }) => {
  await page.goto('/today');
  await page.getByRole('region', { name: '新題' }).getByRole('button', { name: /視窗/ }).click();
  await page.getByRole('menuitem', { name: /二分/ }).click();
  await page.reload();
  await expect(page.getByRole('region', { name: '新題' }).getByRole('button', { name: /二分/ })).toBeVisible();
});
