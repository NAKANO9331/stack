/**
 * 側邊欄與各頁共用的精簡導覽資料（階段 → 主題 → 課程）。
 * 由 scripts/generate/gen-pattern-nav.js 從課程資料產生；只含名稱與 id，client 元件可以放心引用，
 * 不會把整包課程內容打進 bundle。
 */
import navData from './nav.json';

export interface NavLesson {
  id: string;
  title: string;
}

export interface NavNode {
  id: string;
  title: string;
  /** 有課程時是主題 id（對應 /patterns/topic/<id>）；規劃中的節點為 null */
  topic: string | null;
  fallback: { label: string; href: string } | null;
  lessons: NavLesson[];
}

export interface NavStage {
  id: string;
  title: string;
  nodes: NavNode[];
}

export const learnNav = navData as unknown as { stages: NavStage[] };

/** 課程所在的節點；課程頁的導覽高亮、麵包屑使用 */
export function findNodeOfLesson(lessonId: string): NavNode | undefined {
  for (const stage of learnNav.stages)
    for (const node of stage.nodes) if (node.lessons.some((l) => l.id === lessonId)) return node;
  return undefined;
}

export const topicHref = (topicId: string) => `/patterns/topic/${topicId}`;
export const lessonHref = (lessonId: string) => `/patterns/${lessonId}`;
export const RECOGNIZER_HREF = '/patterns/recognizer';
