import { describe, expect, it } from 'vitest';
import bank from '@/data/allTopicsData.json';
import levelData from '@/data/problemLevels.json';
import listData from '@/data/problemLists.json';
import { problemListTags } from '@/lib/problemLists';

const rows = bank.flatMap((chapters, i) =>
  chapters.flatMap((c) => c.subsections.flatMap((s) => s.problems.map((p) => ({ p, topic: i + 1, chapter: c.id, subsection: s.id })))));
const numbers = new Set(rows.map((r) => r.p.number));

describe('題庫資料', () => {
  it('題單裡的每一題都收錄在題庫', () => {
    for (const [name, list] of Object.entries(listData.lists))
      expect((list as number[]).filter((n) => !numbers.has(n)), name).toEqual([]);
  });
  it('每一題剛好有一個官方難度', () => {
    const all = Object.values(levelData.levels).flat();
    expect(new Set(all).size).toBe(all.length);
    expect([...numbers].filter((n) => !all.includes(n))).toEqual([]);
  });
  it('id、題號、題名、網址在所有主題中一致', () => {
    const seen = new Map<number, string>();
    for (const { p } of rows) {
      const key = `${p.title}|${p.url}`;
      expect(p.id).toBe(`lc${p.number}`);
      expect(p.url).toMatch(/^https:\/\/leetcode\.com\/problems\/[a-z0-9-]+\/$/);
      expect(seen.get(p.number) ?? key).toBe(key);
      seen.set(p.number, key);
    }
  });
  it('題目記錄的位置與實際位置相符', () => {
    expect(rows.filter(({ p, topic, chapter, subsection }) =>
      p.topicId !== topic || p.chapterId !== chapter || p.subsectionId !== subsection).length).toBe(0);
  });
  it('同一章的小節 id 不重複', () => {
    for (const c of bank.flat()) {
      const ids = c.subsections.map((s) => s.id);
      expect(new Set(ids).size, c.title).toBe(ids.length);
    }
  });
  it('題名與章節沒有簡轉繁錯字或大陸用語', () => {
    const bad = /皇後|若乾|打家劫捨|標簽|鍊[錶表]|週長|[鏈链]表|字符|(?<!整)數組(?!合)|隊列|二叉|異或|指針|單調棧|元音|公約數|游戲/;
    const names = [...rows.map((r) => r.p.title), ...bank.flat().flatMap((c) => [c.title, ...c.subsections.map((s) => s.title)])];
    expect(names.filter((t) => bad.test(t))).toEqual([]);
  });
  it('題目卡片最多三個標籤', () => {
    for (const n of numbers) expect(problemListTags(n).length).toBeLessThanOrEqual(3);
  });
});
