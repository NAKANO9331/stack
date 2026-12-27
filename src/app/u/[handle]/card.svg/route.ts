import { renderCard } from '@/features/profile/card';
import { publicStatsOf } from '@/features/profile/server';
import { prisma } from '@/lib/prisma';

export async function GET(_request: Request, { params }: { params: Promise<{ handle: string }> }) {
  const { handle } = await params;
  const stats = await publicStatsOf(prisma, handle);
  if (!stats) return new Response('找不到這份公開歷程', { status: 404, headers: { 'Cache-Control': 'no-store' } });
  return new Response(renderCard(handle.toLowerCase(), stats), {
    // 停止公開後，最多 10 分鐘就會失效（GitHub 自己的圖片快取另計）
    headers: { 'Content-Type': 'image/svg+xml; charset=utf-8', 'Cache-Control': 'public, max-age=0, s-maxage=600' },
  });
}
