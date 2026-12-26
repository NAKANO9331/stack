import data from '@/data/problemLists.json';

/**
 * 常見題單（LeetCode 75、Hot 100 等）與題目的對應。
 * 資料來源見 src/data/problemLists.json 的 _source；題號是 LeetCode 的題目編號。
 */
export type ProblemListId = 'top100' | 'lc75' | 'top150' | 'blind75' | 'neetcode150';

export interface ProblemListMeta {
  id: ProblemListId;
  /** 題目卡片上的短標籤 */
  label: string;
  /** 完整名稱（提示文字） */
  name: string;
  /** 標籤前的小圓點顏色 */
  color: string;
}

/** 依顯示優先順序排列：一題最多顯示 3 個標籤，取前面的 */
export const PROBLEM_LISTS: ProblemListMeta[] = [
  { id: 'top100', label: 'Hot 100', name: 'LeetCode 熱題 100（Top 100 Liked）', color: '#e5484d' },
  { id: 'lc75', label: 'LeetCode 75', name: 'LeetCode 75 學習計畫', color: '#0071e3' },
  { id: 'top150', label: '面試 150', name: '面試經典 150 題（Top Interview 150）', color: '#8e4ec6' },
  { id: 'blind75', label: 'Blind 75', name: 'Blind 75', color: '#f76b15' },
  { id: 'neetcode150', label: 'NeetCode 150', name: 'NeetCode 150', color: '#12a594' },
];

export const MAX_PROBLEM_TAGS = 3;

const lists = (data as unknown as { lists: Record<ProblemListId, number[]> }).lists;

/** 題號 → 所屬的全部題單（依優先順序） */
const membership = new Map<number, ProblemListId[]>();
for (const meta of PROBLEM_LISTS) {
  for (const n of lists[meta.id] ?? []) {
    const ids = membership.get(n);
    if (ids) ids.push(meta.id);
    else membership.set(n, [meta.id]);
  }
}

const toNumber = (n: number | string) => (typeof n === 'number' ? n : Number.parseInt(n, 10));

/** 這題所屬的全部題單 */
export function problemLists(number: number | string): ProblemListId[] {
  return membership.get(toNumber(number)) ?? [];
}

/**
 * 題目卡片上要顯示的標籤，最多 3 個。
 * Blind 75 全部包含在 NeetCode 150 裡，兩個都有時只顯示 Blind 75。
 */
export function problemListTags(number: number | string): ProblemListMeta[] {
  const ids = problemLists(number);
  const shown = ids.includes('blind75') ? ids.filter((id) => id !== 'neetcode150') : ids;
  return shown.slice(0, MAX_PROBLEM_TAGS).map((id) => PROBLEM_LISTS.find((m) => m.id === id)!);
}

/** 篩選：沒有選任何題單時全部通過；選了就只留屬於其中任一題單的題目 */
export function matchesListFilter(number: number | string, selected: ReadonlySet<ProblemListId>): boolean {
  if (selected.size === 0) return true;
  return problemLists(number).some((id) => selected.has(id));
}
