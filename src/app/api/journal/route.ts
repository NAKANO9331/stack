import { NextResponse } from 'next/server';
import { getServerSession } from 'next-auth/next';
import type { Session } from 'next-auth';
import { syncJournal } from '@/features/journal/server';
import { syncRequestSchema } from '@/features/journal/protocol';
import { authOptions } from '@/lib/auth';
import { prisma } from '@/lib/prisma';
import { getUserPermissions } from '@/lib/syncPolicy';

const fail = (status: number, error: string) => NextResponse.json({ error }, { status });

export async function POST(request: Request) {
  try {
    const session = (await getServerSession(authOptions)) as Session | null;
    if (!session?.user?.id) return fail(401, '請先登入');
    if (!getUserPermissions(session.user.email).canSyncToCloud) return fail(403, '這個帳號沒有開放雲端同步');

    const body = syncRequestSchema.safeParse(await request.json().catch(() => null));
    if (!body.success) return fail(400, '資料格式錯誤');
    return NextResponse.json(await syncJournal(prisma, session.user.id, body.data));
  } catch (error) {
    console.error('Journal sync failed:', error);
    return fail(500, '同步失敗');
  }
}
