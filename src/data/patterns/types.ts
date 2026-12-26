
/** 題目在課程中的角色：例題先看、練習自己做、挑戰是變形 */
export type ProblemRole = 'example' | 'practice' | 'challenge';

/** 同一個技巧裡，不同例題真正「不一樣」的地方；欄位由主題的 deltaColumns 決定 */
export type PatternDelta = Record<string, string> & { why?: string };

export interface PatternProblem {
  /** LeetCode 題號，用來對應題庫（allTopicsData）裡的題目 */
  number: number;
  role: ProblemRole;
  /** 這題的關鍵，一句話 */
  note?: string;
  /** 例題才有：與同技巧其他例題的差異 */
  delta?: PatternDelta;
}

export interface Pattern {
  /** 網址片段，也是 code/ 底下的資料夾名稱 */
  id: string;
  title: string;
  order: number;
  /** 視覺化情境 id（對應主題 viz 種類下的 scenarios）；沒有就不顯示演示 */
  viz?: string;
  /** 一句話關鍵 */
  oneLiner: string;
  /** 觸發訊號：題目出現什麼，就該想到這個技巧 */
  signals: string[];
  brute: { idea: string; waste: string; cost: string };
  optimized: { idea: string; cost: string };
  /** 要維護的狀態 */
  state: string;
  invariant: string;
  /** 適用前提（失效的條件） */
  requires: string;
  exactly?: { title: string; body: string };
  article?: { label: string; href: string };
  /** 這一課模板裡的 `# @標記`；沒有填就用主題的 markers（trace 類主題每課階段不同，所以要逐課宣告） */
  markers?: string[];
  pitfalls: { wrong: string; right: string; why: string }[];
  problems: PatternProblem[];
}

export type VizKind = 'window' | 'search' | 'trace';

export interface ColumnDef {
  key: string;
  label: string;
}

export interface PatternTopic {
  id: string;
  title: string;
  summary: string;
  /** 視覺化種類：window = 滑動視窗，search = 二分搜尋，trace = 逐步軌跡（資料驅動，見 traces/） */
  viz: VizKind;
  /** 模板程式碼裡必須出現的 `# @標記`（也是視覺化高亮的階段） */
  markers?: string[];
  /** 例題差異表的欄位（每題 delta 必須提供這些 key） */
  deltaColumns: ColumnDef[];
  /** 各技巧對照表的欄位 */
  compareColumns: ColumnDef[];
  /** 各技巧的對照：每格內容依 compareColumns */
  compare: { pattern: string; cells: Record<string, string> }[];
  /** 課程頁各區塊的說明文字 */
  copy: { code: string; delta: string; compare: string; vizHint: string };
}

export interface PatternTopicWithPatterns extends PatternTopic {
  patterns: Pattern[];
}

// ---- 學習路線 ----

export interface PathNode {
  id: string;
  title: string;
  /** 有 topic 代表已有完整課程（對應 PatternTopic.id）；沒有就是規劃中 */
  topic?: string;
  /** 先修：這些節點學過再來會比較順 */
  after?: string[];
  /** 為什麼排在這裡 */
  why: string;
  /** 還沒有課程時，先看哪篇現有文章 */
  fallback?: { label: string; href: string };
}

export interface PathStage {
  id: string;
  title: string;
  summary: string;
  nodes: PathNode[];
}

export interface LearningPath {
  stages: PathStage[];
}

// ---- 題型辨識器 ----
export type RecognizerResult =
  | { kind: 'pattern'; pattern: string; why: string; anchor?: string }
  | { kind: 'none'; title: string; body: string };

export interface RecognizerOption {
  label: string;
  /** 前往下一題 */
  next?: string;
  /** 或直接給出結論 */
  result?: RecognizerResult;
}

export interface RecognizerNode {
  question: string;
  help?: string;
  options: RecognizerOption[];
}

export interface RecognizerData {
  start: string;
  nodes: Record<string, RecognizerNode>;
}

// ---- 課程頁用的資料（由 lib/patterns/server.ts 組出，傳給元件） ----

/** 技巧裡的題號 + 題庫裡的標題、連結、難度 */
export interface ResolvedProblem {
  /** 題庫裡的題目 id，用來讀寫完成進度 */
  id: string;
  /** 這題在題庫中所屬的主題；完成進度依主題分開記錄 */
  topicId: number;
  number: number;
  title: string;
  url: string;
  difficulty?: number;
  isPremium?: boolean;
  role: ProblemRole;
  note?: string;
  delta?: PatternDelta;
}

/** 模板或例題的程式碼 */
export interface CodeSampleData {
  id: string;
  label: string;
  python: string;
  cpp: string | null;
}

// ---- 通用逐步軌跡演示（traces/<id>.json，由 scripts/generate/gen_traces.py 產生並驗證） ----

export type TraceTone = 'blue' | 'orange' | 'green' | 'red' | 'dark' | 'gray';

export interface TraceStep {
  /** 對應模板裡的 `# @phase` 標記 */
  phase: string;
  /** 指標標籤；pos 預設 bottom（格子下面），top 在格子上面 */
  marks: { at: number; label: string; pos?: 'top' | 'bottom' }[];
  /** 格子樣式：a = 藍（視窗或範圍）、b = 綠（答案）、x = 紅（已排除）、hot = 粗框（目前處理） */
  cls: Record<string, 'a' | 'b' | 'x' | 'hot'>;
  /** 這一步的陣列內容；沒有就用 scenario.cells（原地修改陣列的題目才需要） */
  cells?: (number | string)[];
  /** 第二列（例如前綴和陣列），整列文字 */
  row2?: string[];
  /** 補充資訊，例如目前的堆疊內容 */
  aux?: string;
  note: string;
  state: string;
  answer: string;
}

export interface TraceScenario {
  id: string;
  problem: string;
  statement: string;
  cells: (number | string)[];
  indexLabel?: string;
  legend: string;
  row2Label?: string;
  phases: Record<string, { label: string; tone: TraceTone }>;
  steps: TraceStep[];
  /** 只給測試用：演算法的最終結果 */
  result: unknown;
}
