import { NextResponse } from 'next/server';
import { getServerSession } from 'next-auth/next';
import type { Session } from 'next-auth';
import { publishSchema } from '@/features/profile/protocol';
import { getProfile, publish, unpublish } from '@/features/profile/server';
import { authOptions } from '@/lib/auth';
import { prisma } from '@/lib/prisma';
import { getUserPermissions } from '@/lib/syncPolicy';

const fail = (status: number, error: string) => NextResponse.json({ error }, { status });

/** 公開的內容來自雲端紀錄，所以只有能同步的帳號可以使用 */
async function withUser(action: (userId: string) => Promise<Response>): Promise<Response> {
  try {
    const session = (await getServerSession(authOptions)) as Session | null;
    if (!session?.user?.id) return fail(401, '請先登入');
    if (!getUserPermissions(session.user.email).canSyncToCloud) return fail(403, '這個帳號沒有開放雲端同步');
    return await action(session.user.id);
  } catch (error) {
    console.error('Public profile failed:', error);
    return fail(500, '暫時無法處理，請稍後再試');
  }
}

export const GET = () => withUser(async (id) => NextResponse.json({ handle: (await getProfile(prisma, id))?.handle ?? null }));

export const PUT = (request: Request) =>
  withUser(async (id) => {
    const body = publishSchema.safeParse(await request.json().catch(() => null));
    if (!body.success) return fail(400, '名稱格式不正確');
    if (!(await publish(prisma, id, body.data))) return fail(409, '這個名稱已經有人使用');
    return NextResponse.json({ handle: body.data.handle });
  });

export const DELETE = () =>
  withUser(async (id) => {
    await unpublish(prisma, id);
    return NextResponse.json({ handle: null });
  });
