import { expect, test } from '@playwright/test';
import { asGuest, collectErrors } from './helpers';

test.beforeEach(({ page }) => asGuest(page));

test('文章有自己的標題、說明與分享圖 @mobile', async ({ page, request }) => {
  const errors = collectErrors(page);
  await page.goto('/articles/08/00_introduction');
  const heading = await page.getByRole('heading', { level: 1 }).innerText();
  await expect(page).toHaveTitle(`${heading} · Stack`);
  await expect(page.locator('meta[property="og:title"]')).toHaveAttribute('content', heading);
  const image = await page.locator('meta[property="og:image"]').getAttribute('content');
  const res = await request.get(new URL(image!).pathname);
  expect(res.headers()['content-type']).toBe('image/png');
  await page.waitForLoadState('networkidle');
  expect(errors).toEqual([]);
});

test('技巧課程的逐步演示與題單可用', async ({ page }) => {
  const errors = collectErrors(page);
  await page.goto('/patterns/fixed-window');
  await expect(page.getByText(/已完成 0 \/ \d+ 題/)).toBeVisible();
  expect(errors).toEqual([]);
});

test('sitemap 裡的網址都能開啟', async ({ request }) => {
  const xml = await (await request.get('/sitemap.xml')).text();
  const paths = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map(([, u]) => new URL(u).pathname);
  expect(paths.length).toBeGreaterThan(150);
  for (const p of paths) expect((await request.get(p)).status(), p).toBe(200);
});

test('安全標頭與不存在的頁面', async ({ request }) => {
  const res = await request.get('/');
  expect(res.headers()).toMatchObject({ 'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY' });
  expect(res.headers()['content-security-policy']).toContain("frame-ancestors 'none'");
  expect((await request.get('/articles/08/nope')).status()).toBe(404);
  expect((await request.post('/api/journal', { data: {} })).status()).not.toBe(200);
});
