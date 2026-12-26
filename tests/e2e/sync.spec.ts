import { expect, test } from '@playwright/test';
import { asMember, checkbox, openTopic } from './helpers';

const FIRST = '定長子字串中母音的最大數目';
const cloudTopic = (ids: string[]) => ({
  topicId: 1,
  problems: [],
  chapters: [
    {
      id: 'fixed-length', title: '', subsections: [
        { id: 'basic', title: '', problems: ids.map((id) => ({ id, topicId: 1, number: id.slice(2), title: id, url: '', completed: true, completedAt: '2026-01-01T00:00:00Z' })) },
      ],
    },
  ],
});

test('登入後打卡會上傳到雲端，並帶上目前看到的版本', async ({ page }) => {
  await asMember(page);
  const posts: { topics: { data: { topicId: number }; baseUpdatedAt: string | null }[] }[] = [];
  await page.route('**/api/sync', async (route) => {
    if (route.request().method() === 'GET') return route.fulfill({ json: { progress: [] } });
    const body = route.request().postDataJSON();
    posts.push(body);
    await route.fulfill({
      json: { results: body.topics.map((t: { data: { topicId: number } }) => ({ topicId: t.data.topicId, status: 'success', updatedAt: '2026-12-26T00:00:00.000Z' })) },
    });
  });
  await openTopic(page, 1);
  await checkbox(page, FIRST).check();
  await expect.poll(() => posts.length).toBe(1);
  expect(posts[0].topics).toHaveLength(1);
  expect(posts[0].topics[0]).toMatchObject({ data: { topicId: 1 }, baseUpdatedAt: null });

  // 第二次上傳要帶上次的版本，伺服器才能發現別台裝置的改動
  await checkbox(page, FIRST).uncheck();
  await expect.poll(() => posts.length).toBe(2);
  expect(posts[1].topics[0].baseUpdatedAt).toBe('2026-12-26T00:00:00.000Z');
});

test('新裝置登入時採用雲端進度', async ({ page }) => {
  await asMember(page);
  await page.route('**/api/sync', (route) =>
    route.fulfill({ json: { progress: [{ topicId: '1', data: cloudTopic(['lc1456']), updatedAt: '2026-12-26T00:00:00.000Z' }] } })
  );
  await openTopic(page, 1);
  await expect(checkbox(page, FIRST)).toBeChecked();
});

test('本地與雲端都有改動時詢問使用者，不會默默覆蓋', async ({ page }) => {
  await page.addInitScript(() =>
    localStorage.setItem('leetcode-tracker-progress-v4', JSON.stringify({ version: 4, topics: { 1: { done: { lc643: '2026-01-02T00:00:00Z' }, extra: [] } } }))
  );
  await asMember(page);
  let posted = false;
  await page.route('**/api/sync', (route) => {
    if (route.request().method() === 'POST') posted = true;
    return route.fulfill({ json: { progress: [{ topicId: '1', data: cloudTopic(['lc1456']), updatedAt: '2026-12-26T00:00:00.000Z' }] } });
  });
  await page.goto('/?tab=1');
  await expect(page.getByText(/合併/).first()).toBeVisible();
  expect(posted).toBe(false);
});
