import { expect, it } from 'vitest';
import { patternTopics } from '@/data/patterns';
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

it('文章與課程使用統一的術語', () => {
  // 列舉、最佳化、走訪、對照測試、堆積、最佳子結構、共同祖先、排容原理、子集合
  const bad = /枚舉|優化|遍歷|對拍|最優|(?:最小|最大|大根|小根)堆(?![積疊])|下標|公共|連通塊|容斥|超時|(?<!元)素數|子集(?!合)/;
  expect(articles.filter((a) => bad.test(a.content + a.metadata.title + a.metadata.description)).map((a) => `${a.folder}/${a.slug}`)).toEqual([]);
  expect(JSON.stringify(patternTopics).match(bad)).toBeNull();
});

it('文章說明實作的都列出複雜度', () => {
  const overview = new Set(['01/00_introduction', '01/10_stl_containers', '02/00_algorithm_overview', '12/00_introduction', '13/00_introduction', '14/00_introduction']);
  expect(articles.filter((a) => !/^\|.*O\(.*\|/m.test(a.content)).map((a) => `${a.folder}/${a.slug}`).filter((id) => !overview.has(id))).toEqual([]);
});
