import { notFound } from 'next/navigation';
import { getAllArticlePaths, getArticle } from '@/lib/articles';
import { OG_SIZE, ogImage } from '@/lib/ogImage';

export const alt = '文章預覽圖';
export const size = OG_SIZE;
export const contentType = 'image/png';
export const dynamicParams = false;

export function generateStaticParams() {
  return getAllArticlePaths(false);
}

export default async function Image({ params }: { params: Promise<{ folder: string; slug: string }> }) {
  const { folder, slug } = await params;
  const article = getArticle(folder, slug);
  if (!article) notFound();
  return ogImage({ kicker: `第 ${Number(folder)} 章`, title: article.metadata.title });
}
