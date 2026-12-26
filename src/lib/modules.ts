/**
 * 系統分成三個模組，每個模組有自己的入口與（需要時）次級導覽：
 *
 *   今日  /today                 到期的複習與接下來的新題
 *   學習  /patterns*、/articles*  課程（路線、辨識器、各課）與文章（依章節的觀念說明）
 *   刷題  /（數字分頁）            依主題勾選 LeetCode 進度
 *   進度  /（dashboard 等）        總覽與分析：只讀取進度，不產生內容
 *
 * 首頁（球體）不屬於任何模組。
 * 刷題與進度仍用 LayoutContext 的 activeTab 切換（同一個網址 `/`），其餘用網址。
 */

export type ModuleId = 'today' | 'learn' | 'practice' | 'progress';

export interface ModuleDef {
  id: ModuleId;
  label: string;
  /** 一句話說明這個模組做什麼，給導覽列的提示文字與模組首頁使用 */
  description: string;
  /** 是否有次級側邊欄；沒有的模組改用頁面上方的子分頁 */
  sidebar: boolean;
}

export const modules: ModuleDef[] = [
  { id: 'today', label: '今日', description: '到期的複習與接下來的新題', sidebar: false },
  { id: 'learn', label: '學習', description: '課程教你辨認題型，文章補齊觀念', sidebar: true },
  { id: 'practice', label: '刷題', description: '依主題整理的題單與進度', sidebar: true },
  { id: 'progress', label: '進度', description: '完成狀況總覽與分析', sidebar: false },
];

export const getModule = (id: ModuleId): ModuleDef => modules.find((m) => m.id === id)!;

/** 進度模組底下的子分頁（對應 LayoutContext 的 activeTab） */
export const progressViews = [
  { tab: 'dashboard', label: '總覽' },
  { tab: 'analytics', label: '分析' },
] as const;

export type ProgressView = (typeof progressViews)[number]['tab'];

export const isProgressView = (tab: string | number): tab is ProgressView =>
  progressViews.some((v) => v.tab === tab);

/** 學習模組底下的兩個分頁：課程（/patterns）與文章（/articles） */
export const learnSections = [
  { id: 'course', label: '課程', href: '/patterns' },
  { id: 'articles', label: '文章', href: '/articles' },
] as const;

export type LearnSection = (typeof learnSections)[number]['id'];

export function learnSection(pathname: string): LearnSection | null {
  if (pathname === '/patterns' || pathname.startsWith('/patterns/')) return 'course';
  if (pathname === '/articles' || pathname.startsWith('/articles/')) return 'articles';
  return null;
}

/** 目前畫面屬於哪個模組；首頁與登入頁等不屬於任何模組，回傳 null */
export function resolveModule(pathname: string, activeTab: string | number): ModuleId | null {
  if (pathname === '/today') return 'today';
  if (learnSection(pathname)) return 'learn';
  if (pathname === '/') {
    if (typeof activeTab === 'number') return 'practice';
    if (isProgressView(activeTab)) return 'progress';
  }
  return null;
}
