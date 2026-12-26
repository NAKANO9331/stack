import { expect, it } from 'vitest';
import robots from '@/app/robots';
import sitemap from '@/app/sitemap';

it('sitemap 收錄首頁與所有文章，網址不重複', () => {
  const urls = sitemap().map((e) => e.url);
  expect(urls.length).toBeGreaterThan(100);
  expect(new Set(urls).size).toBe(urls.length);
  expect(urls.every((u) => URL.canParse(u))).toBe(true);
});
it('robots 指向 sitemap，且不開放 API', () => {
  const r = robots();
  expect(r.sitemap).toMatch(/\/sitemap\.xml$/);
  expect(r.rules).toMatchObject({ disallow: '/api/' });
});
