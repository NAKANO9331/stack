import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import PublicProfileView from '@/features/profile/PublicProfileView';
import { publicStatsOf } from '@/features/profile/server';
import { allTopicsData } from '@/data/allTopicsData';
import { prisma } from '@/lib/prisma';

export const dynamic = 'force-dynamic';

type Props = { params: Promise<{ handle: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const handle = (await params).handle.toLowerCase();
  return { title: `${handle} 的刷題歷程`, description: '完成題數、每日練習與各主題進度。', robots: { index: false } };
}

const problems = new Map(allTopicsData.flatMap((t) => t.flatMap((c) => c.subsections.flatMap((s) => s.problems))).map((p) => [p.id, p]));

export default async function PublicProfilePage({ params }: Props) {
  const { handle } = await params;
  const stats = await publicStatsOf(prisma, handle);
  if (!stats) notFound();
  const recent = stats.recent.flatMap(({ problemId, day }) => {
    const p = problems.get(problemId);
    return p ? [{ id: p.id, number: p.number, title: p.title, url: p.url, day }] : [];
  });
  return <PublicProfileView handle={handle.toLowerCase()} stats={stats} recent={recent} />;
}
