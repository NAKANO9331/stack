import type { PrismaClient } from '@/generated/prisma/client';
import { fromTopicProgress } from './legacy';
import type { SyncRequest, SyncResponse } from './protocol';

/**
 * 取回變動時往前多看的時間。兩個請求同時寫入時，先開始的可能較晚完成，
 * 重疊一段才不會漏掉；重複收到的紀錄合併後結果不變。
 */
const OVERLAP_MS = 2 * 60_000;

/** 第一次同步時，把舊版的整包進度轉成作答紀錄。舊資料表只讀不寫。 */
async function importLegacy(db: PrismaClient, userId: string, syncedAt: Date) {
  const rows = await db.userProgress.findMany({ where: { userId }, select: { progressData: true } });
  const { attempts } = fromTopicProgress(rows.map((r) => r.progressData));
  if (attempts.length > 0)
    await db.attempt.createMany({ data: attempts.map((a) => ({ ...a, userId, syncedAt })), skipDuplicates: true });
}

export async function syncJournal(db: PrismaClient, userId: string, request: SyncRequest, now = new Date()): Promise<SyncResponse> {
  if (request.cursor === null) await importLegacy(db, userId, now);

  if (request.attempts.length > 0) {
    // 紀錄的內容不可修改：已經存在的直接略過
    await db.attempt.createMany({ data: request.attempts.map((a) => ({ ...a, userId, syncedAt: now })), skipDuplicates: true });
    const voided = request.attempts.filter((a) => a.voided).map((a) => a.id);
    if (voided.length > 0)
      await db.attempt.updateMany({ where: { userId, id: { in: voided }, voided: false }, data: { voided: true, syncedAt: now } });
  }

  if (request.notes.length > 0) {
    await db.note.createMany({ data: request.notes.map((n) => ({ ...n, userId, syncedAt: now })), skipDuplicates: true });
    for (const { problemId, text, updatedAt } of request.notes)
      await db.note.updateMany({
        where: { userId, problemId, updatedAt: { lt: updatedAt } },
        data: { text, updatedAt, syncedAt: now },
      });
  }

  const since = request.cursor ? { syncedAt: { gte: new Date(Date.parse(request.cursor) - OVERLAP_MS) } } : {};
  const [attempts, notes] = await Promise.all([
    db.attempt.findMany({
      where: { userId, ...since },
      select: { id: true, problemId: true, result: true, at: true, voided: true },
    }),
    db.note.findMany({ where: { userId, ...since }, select: { problemId: true, text: true, updatedAt: true } }),
  ]);
  return {
    cursor: now.toISOString(),
    attempts: attempts.map((a) => ({ ...a, at: a.at.toISOString() })),
    notes: notes.map((n) => ({ ...n, updatedAt: n.updatedAt.toISOString() })),
  };
}
