'use client';

import { useEffect, useRef, useState } from 'react';
import { useAuth } from '@/hooks/useAuth';
import { BATCH, syncResponseSchema, type SyncRequest } from './protocol';
import { applySync, attachAccount, getState } from './store';
import { useJournalState } from './useJournal';

const PUSH_DELAY_MS = 1500;
const REFRESH_INTERVAL_MS = 60_000;

/** 送出一批尚未同步的變動並取回其他裝置的變動；重複到全部送完 */
async function syncOnce(userId: string): Promise<void> {
  for (;;) {
    const { attempts, notes, cursor, outbox, owner } = getState();
    if (owner !== userId) return;
    const pendingAttempts = new Set(outbox.attempts.slice(0, BATCH));
    const pendingNotes = new Set(outbox.notes.slice(0, BATCH));
    const request: SyncRequest = {
      cursor,
      attempts: attempts.filter((a) => pendingAttempts.has(a.id)),
      notes: notes.filter((n) => pendingNotes.has(n.problemId)),
    };
    const response = await fetch('/api/journal', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    });
    if (!response.ok) throw new Error(`Journal sync: ${response.status}`);
    applySync(userId, request, syncResponseSchema.parse(await response.json()));
    if (outbox.attempts.length <= BATCH && outbox.notes.length <= BATCH) return;
  }
}

/** 登入且有權限時自動同步；整個網站只需要掛載一次 */
export function useJournalSync(): { isSyncing: boolean } {
  const { user, canSync } = useAuth();
  const userId = canSync ? user?.id : undefined;
  const [isSyncing, setIsSyncing] = useState(false);
  const queue = useRef<Promise<void>>(Promise.resolve());
  const lastSync = useRef(0);
  const { outbox } = useJournalState();
  const hasPending = outbox.attempts.length + outbox.notes.length > 0;

  // 依序執行，避免兩次同步交錯；失敗時變動仍在待送清單，下次再送
  const run = useRef(() => {});
  useEffect(() => {
    run.current = () => {
      if (!userId) return;
      queue.current = queue.current.then(async () => {
        setIsSyncing(true);
        try {
          await syncOnce(userId);
          lastSync.current = Date.now();
        } catch (error) {
          console.error('Cloud sync failed:', error);
        } finally {
          setIsSyncing(false);
        }
      });
    };
  }, [userId]);

  useEffect(() => {
    if (!userId) return;
    attachAccount(userId);
    run.current();
    const onVisibility = () => {
      const pending = getState().outbox;
      if (document.visibilityState === 'hidden') {
        if (pending.attempts.length + pending.notes.length > 0) run.current();
      } else if (Date.now() - lastSync.current > REFRESH_INTERVAL_MS) run.current();
    };
    const onOnline = () => run.current();
    document.addEventListener('visibilitychange', onVisibility);
    window.addEventListener('online', onOnline);
    return () => {
      document.removeEventListener('visibilitychange', onVisibility);
      window.removeEventListener('online', onOnline);
    };
  }, [userId]);

  // 停止操作片刻後才上傳，連續勾選只送一次
  useEffect(() => {
    if (!userId || !hasPending) return;
    const timer = setTimeout(() => run.current(), PUSH_DELAY_MS);
    return () => clearTimeout(timer);
  }, [userId, outbox, hasPending]);

  return { isSyncing };
}
