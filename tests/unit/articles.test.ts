import { expect, it } from 'vitest';
import { getAllArticlePaths, getArticle } from '@/lib/articles';

const articles = getAllArticlePaths(false).map(({ folder, slug }) => getArticle(folder, slug)!);

it('每篇文章都有標題與說明（分頁標題、搜尋結果、分享圖會用到）', () => {
  expect(articles.length).toBeGreaterThan(100);
  expect(articles.filter((a) => !a.metadata.title || !a.metadata.description).map((a) => `${a.folder}/${a.slug}`)).toEqual([]);
});

it('文章沒有簡轉繁錯字或大陸用語', () => {
  const bad = /皇後|若乾|標簽|鍊[錶表]|週長|鏈表|字符|(?<!整)數組(?!合)|隊列|二叉樹|異或|指針/;
  expect(articles.filter((a) => bad.test(a.content + a.metadata.title)).map((a) => `${a.folder}/${a.slug}`)).toEqual([]);
});
