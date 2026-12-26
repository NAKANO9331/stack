import type { ProblemListId } from '@/lib/problemLists';
import type { ProblemLevel } from '@/lib/problemCategories';

/** public/problem-index.json 的一筆（欄位用短名稱以縮小檔案，見 scripts/build/generate-search-index.js） */
export interface ProblemIndexEntry {
  /** 題號 */
  n: number;
  /** 題庫中的題目 id（刷題頁卡片的 id） */
  i: string;
  /** 中文標題 */
  t: string;
  /** LeetCode slug（英文，可搜尋英文題名） */
  s: string;
  /** 跳轉目標的主題 */
  tp: number;
  /** 章節：problem-index.json 的 chapters 索引 */
  c: number;
  p?: 1;
  lv?: ProblemLevel;
  ls?: ProblemListId[];
  /** 也出現在這些主題 */
  o?: number[];
}

export interface ProblemIndex {
  chapters: string[];
  problems: ProblemIndexEntry[];
}

/** 搜尋用：補上可比對的英文題名與題號字串 */
export interface SearchProblem extends ProblemIndexEntry {
  english: string;
  numberText: string;
  chapter: string;
}
