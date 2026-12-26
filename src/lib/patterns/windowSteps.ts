/**
 * 滑動視窗的逐步演示：把演算法每一步（加入、檢查、更新、縮小）展開成一串步驟。
 *
 * 這個檔案刻意不依賴 React 與其他模組，也不使用只有 TypeScript 才有的執行期語法，
 * 所以可以直接用 Node 執行測試（tests/patterns/windowSteps.test.mjs）。
 * 步驟的順序與 src/data/patterns/code/<pattern>/template.py 的 `# @phase` 標記一一對應。
 */

export type Phase = 'add' | 'check' | 'update' | 'shrink' | 'done';
export type VizMode = 'fixed' | 'longest' | 'shortest' | 'count';
export type Item = number | string;

export interface VizStep {
  phase: Phase;
  /** 視窗起點（含） */
  left: number;
  /** 視窗終點（含）；視窗為空時 right = left - 1 */
  right: number;
  /** 視窗狀態，例如「和 = 5」 */
  state: string;
  /** 這一步發生了什麼 */
  note: string;
  /** 目前的答案，例如「最長 = 3」 */
  answer: string;
  /** 目前最佳視窗（含端點）；沒有則為 null */
  best: [number, number] | null;
  /** 只有 done 步驟有：最終答案 */
  value?: number;
}

interface Adapter {
  add(x: Item): void;
  remove(x: Item): void;
  state(): string;
  valid(): boolean;
  /** 不合法的原因 */
  why(): string;
  /** 定長視窗：目前視窗的值 */
  value(): number;
}

export interface VizScenario {
  id: string;
  mode: VizMode;
  /** 例如「LC 209 · 長度最小的子陣列」 */
  problem: string;
  /** 題目一句話 */
  statement: string;
  items: Item[];
  /** 定長視窗的視窗長度 */
  k?: number;
  make(): Adapter;
}

const fmt = (x: Item): string => (typeof x === 'string' ? `「${x}」` : String(x));

function sub(items: Item[], i: number, j: number): string {
  const part = items.slice(i, j + 1);
  return typeof items[0] === 'string' ? part.join('') : `[${part.join(',')}]`;
}

export function buildSteps(s: VizScenario): VizStep[] {
  const w = s.make();
  const items = s.items;
  const steps: VizStep[] = [];
  let best: [number, number] | null = null;
  let answer = '';

  const push = (phase: Phase, left: number, right: number, note: string, extra?: Partial<VizStep>) =>
    steps.push({ phase, left, right, state: w.state(), note, answer, best, ...extra });

  if (s.mode === 'fixed') {
    const k = s.k as number;
    let bestVal: number | null = null;
    answer = '最大 = —';
    for (let right = 0; right < items.length; right++) {
      w.add(items[right]);
      push('add', Math.max(0, right - k + 1), right, `右端 ${fmt(items[right])} 進視窗`);
      const left = right - k + 1;
      if (left < 0) {
        push('check', 0, right, `視窗只有 ${right + 1} 格，還沒到 k = ${k}，先繼續填`);
        continue;
      }
      const v = w.value();
      if (bestVal === null || v > bestVal) {
        bestVal = v;
        best = [left, right];
      }
      answer = `最大 = ${bestVal}`;
      push('update', left, right, `視窗剛好 ${k} 格，值 = ${v}；目前最大 = ${bestVal}`);
      w.remove(items[left]);
      push('shrink', left + 1, right, `左端 ${fmt(items[left])} 離開，準備下一輪`);
    }
    const b = best ?? [0, -1];
    push('done', b[0], b[1], `掃描結束，答案 = ${bestVal}`, { value: bestVal ?? 0 });
    return steps;
  }

  if (s.mode === 'longest' || s.mode === 'count') {
    const counting = s.mode === 'count';
    let left = 0;
    let bestLen = 0;
    let total = 0;
    answer = counting ? '累計 = 0' : '最長 = 0';
    for (let right = 0; right < items.length; right++) {
      w.add(items[right]);
      push('add', left, right, `右端 ${fmt(items[right])} 進視窗`);
      push(
        'check',
        left,
        right,
        w.valid() ? '視窗合法，不用縮' : `不合法：${w.why()}，開始縮`
      );
      while (!w.valid() && left <= right) {
        w.remove(items[left]);
        left++;
        push('shrink', left, right, `左端 ${fmt(items[left - 1])} 離開`);
        push(
          'check',
          left,
          right,
          w.valid() ? '合法了，停止縮' : `還是不合法：${w.why()}，繼續縮`
        );
      }
      const len = right - left + 1;
      if (counting) {
        total += len;
        answer = `累計 = ${total}`;
        const list = Array.from({ length: len }, (_, t) => sub(items, left + t, right)).join('、');
        push(
          'update',
          left,
          right,
          len === 0
            ? `視窗是空的，以 ${fmt(items[right])} 結尾的合法子陣列有 0 個；累計 ${total}`
            : `以 ${fmt(items[right])} 結尾的合法子陣列有 ${len} 個：${list}；累計 ${total}`
        );
      } else {
        if (len > bestLen) {
          bestLen = len;
          best = [left, right];
        }
        answer = `最長 = ${bestLen}`;
        push('update', left, right, `視窗合法，長度 ${len}；最長 = ${bestLen}`);
      }
    }
    const b = best ?? [0, -1];
    push(
      'done',
      counting ? 0 : b[0],
      counting ? -1 : b[1],
      counting ? `掃描結束，共 ${total} 個` : `掃描結束，最長 = ${bestLen}`,
      { value: counting ? total : bestLen }
    );
    return steps;
  }

  // shortest
  let left = 0;
  let bestLen = Infinity;
  answer = '最短 = 尚未找到';
  for (let right = 0; right < items.length; right++) {
    w.add(items[right]);
    push('add', left, right, `右端 ${fmt(items[right])} 進視窗`);
    push(
      'check',
      left,
      right,
      w.valid() ? '視窗合法：盡量縮，縮之前先記錄' : `還不合法：${w.why()}，繼續往右擴張`
    );
    while (w.valid() && left <= right) {
      const len = right - left + 1;
      if (len < bestLen) {
        bestLen = len;
        best = [left, right];
      }
      answer = `最短 = ${bestLen}`;
      push('update', left, right, `先記錄：長度 ${len}；最短 = ${bestLen}`);
      w.remove(items[left]);
      left++;
      push('shrink', left, right, `左端 ${fmt(items[left - 1])} 離開`);
      push(
        'check',
        left,
        right,
        w.valid() ? '仍然合法，繼續縮' : `不合法了：${w.why()}，停止縮，回去擴張`
      );
    }
  }
  const b = best ?? [0, -1];
  push(
    'done',
    b[0],
    b[1],
    bestLen === Infinity ? '掃描結束，沒有合法視窗，答案 = 0' : `掃描結束，最短 = ${bestLen}`,
    { value: bestLen === Infinity ? 0 : bestLen }
  );
  return steps;
}

// ---------------------------------------------------------------- 範例資料

function sumAdapter(target: number | null, mode: 'ge' | 'none'): () => Adapter {
  return () => {
    let total = 0;
    return {
      add: (x) => void (total += x as number),
      remove: (x) => void (total -= x as number),
      state: () => (mode === 'ge' ? `和 = ${total}（目標 ≥ ${target}）` : `和 = ${total}`),
      valid: () => (mode === 'ge' ? total >= (target as number) : true),
      why: () => `和 ${total} < ${target}`,
      value: () => total,
    };
  };
}

function distinctAdapter(): Adapter {
  const win: string[] = [];
  const dup = (): string | null => {
    const seen = new Set<string>();
    for (const c of win) {
      if (seen.has(c)) return c;
      seen.add(c);
    }
    return null;
  };
  return {
    add: (x) => void win.push(x as string),
    remove: () => void win.shift(),
    state: () => `視窗 = ${win.length ? win.join('') : '（空）'}`,
    valid: () => dup() === null,
    why: () => `${fmt(dup() as string)} 重複出現`,
    value: () => win.length,
  };
}

function productAdapter(limit: number): Adapter {
  let p = 1;
  return {
    add: (x) => void (p *= x as number),
    remove: (x) => void (p /= x as number),
    state: () => `乘積 = ${p}（要求 < ${limit}）`,
    valid: () => p < limit,
    why: () => `乘積 ${p} ≥ ${limit}`,
    value: () => p,
  };
}

export const scenarios: Record<VizMode, VizScenario> = {
  fixed: {
    id: 'fixed',
    mode: 'fixed',
    problem: 'LC 643 · 子陣列最大平均數 I（改求最大和）',
    statement: '長度恰好為 k = 4 的連續子陣列中，和最大是多少？',
    items: [1, 12, -5, -6, 50, 3],
    k: 4,
    make: sumAdapter(null, 'none'),
  },
  longest: {
    id: 'longest',
    mode: 'longest',
    problem: 'LC 3 · 無重複字元的最長子字串',
    statement: '字串中沒有重複字元的最長連續子字串有多長？',
    items: ['p', 'w', 'w', 'k', 'e', 'w'],
    make: distinctAdapter,
  },
  shortest: {
    id: 'shortest',
    mode: 'shortest',
    problem: 'LC 209 · 長度最小的子陣列',
    statement: '和 ≥ 7 的連續子陣列中，最短的有多長？（元素皆為正數）',
    items: [2, 3, 1, 2, 4, 3],
    make: sumAdapter(7, 'ge'),
  },
  count: {
    id: 'count',
    mode: 'count',
    problem: 'LC 713 · 乘積小於 K 的子陣列',
    statement: '乘積 < 100 的連續子陣列有幾個？',
    items: [10, 5, 2, 6],
    make: () => productAdapter(100),
  },
};
