/**
 * 二分搜尋的逐步演示：把「第一個讓判斷成立的位置」的每一步（看範圍、取中間、問判斷、丟掉一半）展開。
 *
 * 和 windowSteps 一樣刻意不依賴 React 與其他模組，也不使用只有 TypeScript 才有的執行期語法，
 * 可直接用 Node 測試（tests/patterns/searchSteps.test.mjs）。
 * 步驟階段與 src/data/patterns/code/<pattern>/template.py 的 `# @phase` 標記一一對應。
 *
 * 約定：格子 i 代表候選值 base + i；lo、hi、mid 都用候選值表示。
 * 搜尋範圍是半開區間 [lo, hi)，hi = base + 格數 是「全都不成立」的哨兵（右邊視為成立）。
 */

export type SearchPhase = 'loop' | 'mid' | 'check' | 'right' | 'left' | 'done';

export interface SearchStep {
  phase: SearchPhase;
  lo: number;
  hi: number;
  /** mid 之後的步驟才有 */
  mid: number | null;
  /** check 之後的步驟才有：判斷是否成立 */
  ok: boolean | null;
  note: string;
  /** 例如「範圍 [2, 5)，還剩 3 個候選」 */
  state: string;
  /** 只有 done 步驟有：最後的 lo */
  value?: number;
}

export interface Probe {
  ok: boolean;
  /** 說明這一格為什麼成立／不成立 */
  text: string;
}

export interface SearchScenario {
  id: string;
  problem: string;
  statement: string;
  /** 每一格顯示的文字 */
  cells: (number | string)[];
  /** 格子 i 的候選值 = base + i */
  base: number;
  /** 格子的意義，例如「下標」或「速度」 */
  cellLabel: string;
  /** 判斷（必須先 false 後 true） */
  probe(value: number): Probe;
  /** 找到 lo 之後，換算成題目的答案 */
  answer(value: number): string;
}

const span = (lo: number, hi: number): string => `範圍 [${lo}, ${hi})，剩 ${Math.max(0, hi - lo)} 個候選`;

export function buildSteps(s: SearchScenario): SearchStep[] {
  const steps: SearchStep[] = [];
  let lo = s.base;
  let hi = s.base + s.cells.length;
  while (lo < hi) {
    steps.push({
      phase: 'loop', lo, hi, mid: null, ok: null,
      note: `候選範圍 [${lo}, ${hi}) 還沒空，繼續。答案一定落在這個範圍內，或剛好是 ${hi}（全都不成立）。`,
      state: span(lo, hi),
    });
    const mid = Math.floor((lo + hi) / 2);
    steps.push({
      phase: 'mid', lo, hi, mid, ok: null,
      note: `取中間：mid = (${lo} + ${hi}) // 2 = ${mid}。`,
      state: span(lo, hi),
    });
    const probe = s.probe(mid);
    steps.push({
      phase: 'check', lo, hi, mid, ok: probe.ok,
      note: `問判斷：${probe.text} → ${probe.ok ? '成立' : '不成立'}。`,
      state: span(lo, hi),
    });
    if (probe.ok) {
      steps.push({
        phase: 'right', lo, hi: mid, mid, ok: true,
        note: `成立：答案在 ${mid} 或更左邊，所以 hi = ${mid}（${mid} 自己要留著，它可能就是答案）。`,
        state: span(lo, mid),
      });
      hi = mid;
    } else {
      steps.push({
        phase: 'left', lo: mid + 1, hi, mid, ok: false,
        note: `不成立：${mid} 和它左邊都不是答案，所以 lo = ${mid + 1}。`,
        state: span(mid + 1, hi),
      });
      lo = mid + 1;
    }
  }
  steps.push({
    phase: 'loop', lo, hi, mid: null, ok: null,
    note: `lo = hi = ${lo}，候選範圍空了，迴圈結束。`,
    state: span(lo, hi),
  });
  steps.push({
    phase: 'done', lo, hi, mid: null, ok: null,
    note: `回傳 lo = ${lo}：它就是第一個讓判斷成立的位置。`,
    state: span(lo, hi),
    value: lo,
  });
  return steps;
}

// ---- 演示情境：每個技巧一個 ----

const lowerItems = [1, 3, 5, 5, 5, 8, 13];
const rotated = [4, 5, 6, 7, 0, 1, 2];
const piles = [3, 6, 7, 11];
const candies = [5, 8, 6];

export const scenarios: Record<string, SearchScenario> = {
  lower: {
    id: 'lower',
    problem: 'LC 35 · 搜尋插入位置（找 5）',
    statement: '已排序陣列 [1, 3, 5, 5, 5, 8, 13]，找第一個 ≥ 5 的位置。',
    cells: lowerItems,
    base: 0,
    cellLabel: '下標',
    probe: (i) => ({
      ok: lowerItems[i] >= 5,
      text: `nums[${i}] = ${lowerItems[i]}，${lowerItems[i]} ≥ 5 嗎？`,
    }),
    answer: (v) => `第一個 ≥ 5 的位置是下標 ${v}`,
  },
  monotone: {
    id: 'monotone',
    problem: 'LC 153 · 旋轉排序陣列的最小值',
    statement: '陣列 [4, 5, 6, 7, 0, 1, 2] 整體不是升序，但「是否 ≤ 最後一個數」先假後真。',
    cells: rotated,
    base: 0,
    cellLabel: '下標',
    probe: (i) => ({
      ok: rotated[i] <= rotated[rotated.length - 1],
      text: `nums[${i}] = ${rotated[i]}，${rotated[i]} ≤ 最後一個數 ${rotated[rotated.length - 1]} 嗎？`,
    }),
    answer: (v) => `最小值在下標 ${v}，等於 ${rotated[v]}`,
  },
  'answer-min': {
    id: 'answer-min',
    problem: 'LC 875 · 愛吃香蕉的珂珂',
    statement: '香蕉堆 [3, 6, 7, 11]，8 小時內吃完；格子是候選速度，找最小的可行速度。',
    cells: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    base: 1,
    cellLabel: '速度',
    probe: (v) => {
      const hours = piles.reduce((t, p) => t + Math.ceil(p / v), 0);
      return { ok: hours <= 8, text: `速度 ${v} 要花 ${hours} 小時，≤ 8 嗎？` };
    },
    answer: (v) => `最小速度 = ${v}`,
  },
  'answer-max': {
    id: 'answer-max',
    problem: 'LC 2226 · 每個小孩最多可以分到多少糖果',
    statement: '糖果堆 [5, 8, 6]，分給 3 個小孩；格子是每人糖果數，找「第一個分不出來」的數，答案是它減 1。',
    cells: [1, 2, 3, 4, 5, 6, 7, 8],
    base: 1,
    cellLabel: '每人幾顆',
    probe: (v) => {
      const people = candies.reduce((t, c) => t + Math.floor(c / v), 0);
      return { ok: people < 3, text: `每人 ${v} 顆，最多分給 ${people} 人，不夠 3 人嗎？` };
    },
    answer: (v) => `第一個分不出來的是 ${v}，所以最多每人 ${v - 1} 顆`,
  },
};
