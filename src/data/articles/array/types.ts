/** 陣列／表格演算法演示的資料格式；由 scripts/generate/gen_array_viz.py 產生，不要手改 JSON。 */
import type { GraphPanel } from '../graph/types';

export interface ArrayPointer {
  /** 指標名稱，例如 left、right、i、mid */
  name: string;
  r: number;
  c: number;
}

export interface ArrayStep {
  /** 這一步在做什麼 */
  t: string;
  /** 每一格顯示的內容（一維陣列就是只有一列） */
  cells: string[][];
  /** 格子狀態，key 是 "列,欄"：cur 目前、win 視窗或候選範圍、done 已確定、rej 排除、hit 答案、g0..g5 分組 */
  c: Record<string, string>;
  /** 指在格子上的指標 */
  ptr: ArrayPointer[];
  /** 資料結構面板（堆疊、佇列、變數…），格式和圖演示相同 */
  p: GraphPanel[];
}

export interface ArrayScenario {
  id: string;
  title: string;
  hint: string;
  /** 表格的列標題、欄標題（一維陣列通常只有欄標題＝索引） */
  rowLabels: string[] | null;
  colLabels: string[] | null;
  result: Record<string, unknown>;
  steps: ArrayStep[];
}
