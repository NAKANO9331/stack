/**
 * 從其他地方（例如搜尋框）要求刷題頁捲動到某一題並短暫標示。
 * 刷題頁可能還沒掛載（使用者在文章頁搜尋），所以先記下來，等刷題頁出現時再取用。
 */
const EVENT = 'stack:problem-focus';
let pending: string | null = null;

export function requestProblemFocus(problemId: string) {
  pending = problemId;
  window.dispatchEvent(new CustomEvent<string>(EVENT, { detail: problemId }));
}

/** 取出尚未處理的要求（取出後就清除） */
export function takePendingProblemFocus(): string | null {
  const id = pending;
  pending = null;
  return id;
}

export function onProblemFocus(callback: (problemId: string) => void): () => void {
  const handler = (e: Event) => callback((e as CustomEvent<string>).detail);
  window.addEventListener(EVENT, handler);
  return () => window.removeEventListener(EVENT, handler);
}
