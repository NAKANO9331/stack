/** 圖演算法演示的資料格式；由 scripts/generate/gen_graph_viz.py 產生，不要手改 JSON。 */

export interface GraphNode {
  id: string;
  /** 座標範圍 0..100 × 0..60 */
  x: number;
  y: number;
}

export interface GraphEdge {
  u: string;
  v: string;
  w?: number;
}

/** 資料結構面板：一串項目（佇列、堆疊…）或一張表（Floyd 的距離表） */
export type GraphPanel =
  | { name: string; items: string[] }
  | { name: string; cols: string[]; rows: string[][]; hot: [number, number][] };

export interface GraphStep {
  /** 這一步在做什麼 */
  t: string;
  /** 節點狀態：cur 目前處理、seen 已發現／在候選、done 已完成、rej 失敗、g0..g5 分組顏色 */
  n: Record<string, string>;
  /** 邊狀態（key 是邊的索引）：tree 已選、act 本步檢查、rej 放棄 */
  e: Record<string, string>;
  /** 節點下方的標籤（距離、dfn/low、入度…） */
  l: Record<string, string>;
  /** 邊上的文字，覆蓋權重（最大流的「流量/容量」） */
  el: Record<string, string>;
  p: GraphPanel[];
}

export interface GraphScenario {
  id: string;
  title: string;
  directed: boolean;
  weighted: boolean;
  /** 圖例／閱讀提示 */
  hint: string;
  nodes: GraphNode[];
  edges: GraphEdge[];
  steps: GraphStep[];
}
