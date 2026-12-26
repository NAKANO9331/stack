'use client';

import { useMemo, useSyncExternalStore } from 'react';
import { problemRecords, type ProblemRecord } from './model';
import { emptyState, getState, subscribe, type JournalState } from './store';

const serverState = () => emptyState;

export function useJournalState(): JournalState {
  return useSyncExternalStore(subscribe, getState, serverState);
}

// 許多元件同時使用同一份日誌，只推算一次
let cache: { attempts: JournalState['attempts']; records: Map<string, ProblemRecord> } | null = null;

function recordsOf(attempts: JournalState['attempts']): Map<string, ProblemRecord> {
  if (cache?.attempts !== attempts) cache = { attempts, records: problemRecords({ attempts, notes: [] }) };
  return cache.records;
}

export function useProblemRecords(): ReadonlyMap<string, ProblemRecord> {
  const { attempts } = useJournalState();
  return useMemo(() => recordsOf(attempts), [attempts]);
}

export function useNote(problemId: string): string {
  const { notes } = useJournalState();
  return notes.find((n) => n.problemId === problemId)?.text ?? '';
}
