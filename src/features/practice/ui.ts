'use client';

import { useSyncExternalStore } from 'react';
import type { Attempt, Result } from '@/features/journal/model';
import { recordAttempt, voidAttempt } from '@/features/journal/store';

/** 作答相關的暫時畫面狀態：提示列、筆記視窗、剛打開的題目。不需要保存 */
export interface ProblemRef {
  id: string;
  title: string;
}

interface PracticeUi {
  /** 剛記錄的作答，顯示在下方的提示列 */
  recorded: { problem: ProblemRef; attempt: Attempt } | null;
  note: ProblemRef | null;
  /** 剛點開 LeetCode 的題目：回來後直接詢問結果 */
  opened: string | null;
}

const initial: PracticeUi = { recorded: null, note: null, opened: null };
let ui = initial;
const listeners = new Set<() => void>();

function set(change: Partial<PracticeUi>) {
  ui = { ...ui, ...change };
  listeners.forEach((l) => l());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

export function usePracticeUi<T>(select: (ui: PracticeUi) => T): T {
  return useSyncExternalStore(subscribe, () => select(ui), () => select(initial));
}

export function record(problem: ProblemRef, result: Result) {
  set({ recorded: { problem, attempt: recordAttempt(problem.id, result) }, opened: ui.opened === problem.id ? null : ui.opened });
}

/** 更正剛才的結果：取消原本那筆，再新增一筆 */
export function correct(result: Result) {
  if (!ui.recorded) return;
  voidAttempt(ui.recorded.attempt);
  record(ui.recorded.problem, result);
}

export function undo() {
  if (ui.recorded) voidAttempt(ui.recorded.attempt);
  set({ recorded: null });
}

export const dismissRecorded = () => set({ recorded: null });
export const openNote = (problem: ProblemRef) => set({ note: problem, recorded: null });
export const closeNote = () => set({ note: null });
export const markOpened = (problemId: string) => set({ opened: problemId });
export const clearOpened = () => set({ opened: null });
