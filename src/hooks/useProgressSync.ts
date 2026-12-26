"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { TopicProgress } from "@/types";
import { applyProgress, decideSync, fingerprint } from "@/lib/progress";
import { useAuth } from "./useAuth";

const META_KEY = "leetcode-tracker-sync";
const PUSH_DELAY_MS = 1500;
const REFRESH_INTERVAL_MS = 60_000;

/** 每個主題上次成功同步時的狀態，用來分辨是哪一邊有改動 */
interface SyncMeta {
  userId: string;
  topics: Record<number, { fp: string; updatedAt: string }>;
}

interface PushResult {
  topicId: number;
  status: "success" | "conflict" | "error";
  updatedAt?: string;
  cloudData?: TopicProgress;
}

export interface SyncConflict {
  local: TopicProgress;
  cloud: TopicProgress;
  /** null 表示雲端沒有這個主題 */
  cloudUpdatedAt: string | null;
}

function loadMeta(): SyncMeta | null {
  try {
    return JSON.parse(localStorage.getItem(META_KEY) ?? "null");
  } catch {
    return null;
  }
}

export function useProgressSync(
  topicProgress: TopicProgress[],
  setTopicProgress: (update: (prev: TopicProgress[]) => TopicProgress[]) => void,
  /** localStorage 已載入完成 */
  ready: boolean
) {
  const { user, canSync } = useAuth();
  const userId = user?.id;
  const enabled = ready && !!userId && canSync;

  const [isSyncing, setIsSyncing] = useState(false);
  const [conflicts, setConflicts] = useState<SyncConflict[]>([]);

  const progressRef = useRef(topicProgress);
  const conflictsRef = useRef<SyncConflict[]>([]);
  const metaRef = useRef<SyncMeta | null>(null);
  const foreignRef = useRef(false);
  const reconciledRef = useRef(false);
  const lastReconcileRef = useRef(0);
  const queueRef = useRef<Promise<void>>(Promise.resolve());

  useEffect(() => {
    progressRef.current = topicProgress;
  }, [topicProgress]);

  const updateConflicts = useCallback((next: SyncConflict[]) => {
    conflictsRef.current = next;
    setConflicts(next);
  }, []);

  const saveMeta = useCallback(() => {
    // 換帳號且衝突未解決前不落地，重新載入時仍會視為他人的資料
    if (foreignRef.current && conflictsRef.current.length > 0) return;
    foreignRef.current = false;
    try {
      localStorage.setItem(META_KEY, JSON.stringify(metaRef.current));
    } catch (error) {
      console.error("Failed to save sync state:", error);
    }
  }, []);

  /** 所有同步動作依序執行，避免互相覆蓋 */
  const enqueue = useCallback((task: () => Promise<void>) => {
    const run = async () => {
      try {
        await task();
      } catch (error) {
        console.error("Cloud sync failed:", error);
      }
    };
    queueRef.current = queueRef.current.then(run);
    return queueRef.current;
  }, []);

  const push = useCallback(
    async (meta: SyncMeta, topics: TopicProgress[]) => {
      setIsSyncing(true);
      try {
        const response = await fetch("/api/sync", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            topics: topics.map((data) => ({
              data,
              baseUpdatedAt: meta.topics[data.topicId]?.updatedAt ?? null,
            })),
          }),
        });
        if (!response.ok) throw new Error(`Sync failed: ${response.status}`);
        const { results } = (await response.json()) as { results: PushResult[] };

        const found: SyncConflict[] = [];
        for (const r of results) {
          const sent = topics.find((t) => t.topicId === r.topicId);
          if (!sent) continue;
          if (r.status === "success" && r.updatedAt) {
            meta.topics[r.topicId] = { fp: fingerprint(sent), updatedAt: r.updatedAt };
          } else if (r.status === "conflict") {
            found.push({
              local: sent,
              cloud: r.cloudData ?? { topicId: r.topicId, chapters: [], problems: [] },
              cloudUpdatedAt: r.updatedAt ?? null,
            });
          }
        }
        if (found.length > 0) updateConflicts([...conflictsRef.current, ...found]);
        saveMeta();
      } finally {
        setIsSyncing(false);
      }
    },
    [saveMeta, updateConflicts]
  );

  const pushDirty = useCallback(async () => {
    if (!reconciledRef.current || !metaRef.current) return;
    // 其他分頁可能剛同步過，採用最新的紀錄以免誤判衝突
    const stored = loadMeta();
    const meta = stored && stored.userId === userId ? stored : metaRef.current;
    metaRef.current = meta;

    const blocked = new Set(conflictsRef.current.map((c) => c.local.topicId));
    const dirty = progressRef.current.filter(
      (tp) =>
        !blocked.has(tp.topicId) && fingerprint(tp) !== (meta.topics[tp.topicId]?.fp ?? "")
    );
    if (dirty.length > 0) await push(meta, dirty);
  }, [push, userId]);

  const reconcile = useCallback(async () => {
    if (!userId || conflictsRef.current.length > 0) return;
    lastReconcileRef.current = Date.now();

    const response = await fetch("/api/sync");
    if (!response.ok) throw new Error(`Failed to fetch progress: ${response.status}`);
    const { progress } = (await response.json()) as {
      progress: { topicId: string; data: TopicProgress; updatedAt: string }[];
    };
    const cloudByTopic = new Map(progress.map((p) => [Number(p.topicId), p]));

    const stored = loadMeta();
    const foreign = !!stored && stored.userId !== userId;
    const meta: SyncMeta = stored && !foreign ? stored : { userId, topics: {} };
    metaRef.current = meta;
    foreignRef.current = foreign;

    const pulls = new Map<number, TopicProgress>();
    const found: SyncConflict[] = [];
    for (const local of progressRef.current) {
      const id = local.topicId;
      const cloud = cloudByTopic.get(id);
      const localFp = fingerprint(local);
      const decision = decideSync({
        localFp,
        cloud: cloud && { fp: fingerprint(cloud.data), updatedAt: cloud.updatedAt },
        base: meta.topics[id],
        foreign,
      });
      if (!cloud) delete meta.topics[id];

      if (decision === "conflict") {
        found.push({
          local,
          cloud: cloud?.data ?? { topicId: id, chapters: [], problems: [] },
          cloudUpdatedAt: cloud?.updatedAt ?? null,
        });
      } else if (cloud && decision === "pull") {
        const adopted = applyProgress(local, cloud.data, "replace");
        pulls.set(id, adopted);
        meta.topics[id] = { fp: fingerprint(adopted), updatedAt: cloud.updatedAt };
      } else if (cloud) {
        // same：兩邊一致；push：指紋與本地不同，接著由 pushDirty 上傳
        meta.topics[id] = { fp: fingerprint(cloud.data), updatedAt: cloud.updatedAt };
      }
    }

    updateConflicts(found);
    if (pulls.size > 0) {
      const adopt = (list: TopicProgress[]) => list.map((tp) => pulls.get(tp.topicId) ?? tp);
      progressRef.current = adopt(progressRef.current);
      setTopicProgress(adopt);
    }
    reconciledRef.current = true;
    saveMeta();
    await pushDirty();
  }, [userId, pushDirty, saveMeta, setTopicProgress, updateConflicts]);

  // 登入後先與雲端對帳；切回分頁時更新其他裝置的進度
  useEffect(() => {
    if (!enabled) return;
    reconciledRef.current = false;
    enqueue(reconcile);

    const handleVisibility = () => {
      if (document.visibilityState === "hidden") {
        // 分頁可能即將關閉，盡力送出；沒送達的改動會在下次對帳時補傳
        enqueue(pushDirty);
      } else if (Date.now() - lastReconcileRef.current > REFRESH_INTERVAL_MS) {
        enqueue(reconcile);
      }
    };
    const handleOnline = () => enqueue(reconcile);
    document.addEventListener("visibilitychange", handleVisibility);
    window.addEventListener("online", handleOnline);
    return () => {
      document.removeEventListener("visibilitychange", handleVisibility);
      window.removeEventListener("online", handleOnline);
      updateConflicts([]);
    };
  }, [enabled, enqueue, reconcile, pushDirty, updateConflicts]);

  // 進度變更後延遲上傳，只傳有改動的主題
  useEffect(() => {
    if (!enabled) return;
    const timer = setTimeout(() => enqueue(pushDirty), PUSH_DELAY_MS);
    return () => clearTimeout(timer);
  }, [enabled, topicProgress, enqueue, pushDirty]);

  const resolveConflicts = useCallback(
    (strategy: "local" | "cloud" | "merge") =>
      enqueue(async () => {
        const meta = metaRef.current;
        if (!meta) return;
        const resolved = new Map<number, TopicProgress>();
        for (const c of conflictsRef.current) {
          const id = c.local.topicId;
          const local = progressRef.current.find((tp) => tp.topicId === id) ?? c.local;
          const result =
            strategy === "local"
              ? local
              : applyProgress(local, c.cloud, strategy === "cloud" ? "replace" : "union");
          resolved.set(id, result);
          if (c.cloudUpdatedAt) {
            meta.topics[id] = {
              // 採用雲端時兩邊已一致；否則記錄雲端指紋，讓本地被視為待上傳
              fp: strategy === "cloud" ? fingerprint(result) : fingerprint(c.cloud),
              updatedAt: c.cloudUpdatedAt,
            };
          } else {
            delete meta.topics[id];
          }
        }
        const adopt = (list: TopicProgress[]) => list.map((tp) => resolved.get(tp.topicId) ?? tp);
        progressRef.current = adopt(progressRef.current);
        if (strategy !== "local") setTopicProgress(adopt);
        updateConflicts([]);
        saveMeta();
        await pushDirty();
      }),
    [enqueue, pushDirty, saveMeta, setTopicProgress, updateConflicts]
  );

  return { isSyncing, conflicts, resolveConflicts };
}
