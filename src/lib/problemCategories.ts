import levelData from '@/data/problemLevels.json';
import { PROBLEM_LISTS, problemLists, type ProblemListId } from './problemLists';

/** LeetCode 官方難度：簡單 / 中等 / 困難。資料來源見 src/data/problemLevels.json 的 _source */
export type ProblemLevel = 'E' | 'M' | 'H';

export interface ProblemLevelMeta {
  id: ProblemLevel;
  label: string;
  short: string;
  color: string;
  bg: string;
}

export const PROBLEM_LEVELS: ProblemLevelMeta[] = [
  { id: 'E', label: '簡單', short: 'Easy', color: '#248a3d', bg: 'rgba(36, 138, 61, 0.1)' },
  { id: 'M', label: '中等', short: 'Medium', color: '#b25000', bg: 'rgba(178, 80, 0, 0.1)' },
  { id: 'H', label: '困難', short: 'Hard', color: '#d70015', bg: 'rgba(215, 0, 21, 0.08)' },
];

const levelOf = new Map<number, ProblemLevel>();
for (const [level, numbers] of Object.entries((levelData as unknown as { levels: Record<ProblemLevel, number[]> }).levels))
  for (const n of numbers) levelOf.set(n, level as ProblemLevel);

const toNumber = (n: number | string) => (typeof n === 'number' ? n : Number.parseInt(n, 10));

/** 這題的官方難度；題庫以外的自訂題目可能沒有 */
export function problemLevel(number: number | string): ProblemLevel | undefined {
  return levelOf.get(toNumber(number));
}

export function levelMeta(level: ProblemLevel | undefined): ProblemLevelMeta | undefined {
  return PROBLEM_LEVELS.find((l) => l.id === level);
}

/** 篩選：沒有選任何難度時全部通過 */
export function matchesLevelFilter(number: number | string, selected: ReadonlySet<ProblemLevel>): boolean {
  if (selected.size === 0) return true;
  const level = problemLevel(number);
  return !!level && selected.has(level);
}

/** 進度頁的「分類」：一個難度或一個題單 */
export type ProblemCategory = ProblemLevel | ProblemListId;

export interface ProblemCategoryMeta {
  id: ProblemCategory;
  group: 'level' | 'list';
  label: string;
  name: string;
  color: string;
}

export const PROBLEM_CATEGORIES: ProblemCategoryMeta[] = [
  ...PROBLEM_LEVELS.map((l) => ({ id: l.id, group: 'level' as const, label: l.label, name: `${l.label}（${l.short}）`, color: l.color })),
  ...PROBLEM_LISTS.map((l) => ({ id: l.id, group: 'list' as const, label: l.label, name: l.name, color: l.color })),
];

export function inCategory(number: number | string, category: ProblemCategory): boolean {
  if (category === 'E' || category === 'M' || category === 'H') return problemLevel(number) === category;
  return problemLists(number).includes(category);
}
