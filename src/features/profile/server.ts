import type { PrismaClient } from '@/generated/prisma/client';
import members from '@/data/topicMembers.json';
import type { PublishRequest } from './protocol';
import { publicStats, type PublicStats } from './stats';

export const getProfile = (db: PrismaClient, userId: string) =>
  db.publicProfile.findUnique({ where: { userId }, select: { handle: true } });

/** 名稱已被別人使用時回傳 false */
export async function publish(db: PrismaClient, userId: string, data: PublishRequest): Promise<boolean> {
  try {
    await db.publicProfile.upsert({ where: { userId }, create: { userId, ...data }, update: data });
    return true;
  } catch (error) {
    if ((error as { code?: string }).code === 'P2002') return false;
    throw error;
  }
}

export const unpublish = (db: PrismaClient, userId: string) => db.publicProfile.deleteMany({ where: { userId } });

/** 沒有公開（或沒有設定資料庫）時為 null */
export async function publicStatsOf(db: PrismaClient, handle: string, now = new Date()): Promise<PublicStats | null> {
  if (!process.env.DATABASE_URL) return null;
  const profile = await db.publicProfile.findUnique({ where: { handle: handle.toLowerCase() } });
  if (!profile) return null;
  const attempts = await db.attempt.findMany({
    where: { userId: profile.userId, voided: false, result: { not: 'failed' } },
    select: { id: true, problemId: true, result: true, at: true, voided: true },
  });
  return publicStats(attempts.map((a) => ({ ...a, at: a.at.toISOString() })), members, profile.timeZone, now);
}
