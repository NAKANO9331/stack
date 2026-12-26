import { expect, type Page } from '@playwright/test';

/** 未登入；直接回應空的 session，不需要資料庫 */
export async function asGuest(page: Page) {
  await page.route('**/api/auth/session', (route) => route.fulfill({ json: {} }));
}

/** 收集主控台錯誤（含 CSP 擋下的請求、hydration 不一致） */
export function collectErrors(page: Page): string[] {
  const errors: string[] = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(String(e)));
  return errors;
}

/** 題目那一行 */
export const row = (page: Page, id: string) => page.locator(`#problem-${id}`).first();
/** 題目前面的圓圈；名稱會反映目前狀態 */
export const mark = (page: Page, id: string) => row(page, id).getByRole('button').first();

export async function openTopic(page: Page, id: number) {
  await page.goto(`/?tab=${id}`);
  await expect(page.locator('[id^="problem-lc"]').first()).toBeVisible();
}

/** 直接放入作答紀錄，模擬先前使用過 */
export async function seedAttempts(page: Page, attempts: { problemId: string; result: string; daysAgo: number }[], notes: { problemId: string; text: string }[] = []) {
  await page.addInitScript(
    ({ attempts, notes }) => {
      if (localStorage.getItem('stack-journal')) return;
      const at = (days: number) => new Date(Date.now() - days * 86_400_000).toISOString();
      localStorage.setItem('stack-journal', JSON.stringify({
        attempts: attempts.map((a, i) => ({ id: `seed-${i}`, problemId: a.problemId, result: a.result, at: at(a.daysAgo), voided: false })),
        notes: notes.map((n) => ({ ...n, updatedAt: at(1) })),
        owner: null, cursor: null, outbox: { attempts: [], notes: [] },
      }));
    },
    { attempts, notes }
  );
}
