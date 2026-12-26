import { expect, type Page } from '@playwright/test';

/** 未登入；測試環境沒有資料庫，session 由這裡模擬 */
export async function asGuest(page: Page) {
  await page.route('**/api/auth/session', (route) => route.fulfill({ json: {} }));
}

export async function asMember(page: Page) {
  await page.route('**/api/auth/session', (route) =>
    route.fulfill({
      json: { user: { id: 'u1', name: '測試', email: 'test@example.com', canSync: true }, expires: '2099-01-01T00:00:00Z' },
    })
  );
}

/** 收集主控台錯誤（含 CSP 擋下的請求、hydration 不一致） */
export function collectErrors(page: Page): string[] {
  const errors: string[] = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(String(e)));
  return errors;
}

export const checkbox = (page: Page, title: string) => page.getByRole('checkbox', { name: new RegExp(`^${title}：`) }).first();

export async function openTopic(page: Page, id: number) {
  await page.goto(`/?tab=${id}`);
  await expect(page.getByRole('checkbox').first()).toBeVisible();
}
