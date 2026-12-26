import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import { getAllArticlePaths, getArticle, getGlobalArticleNavigation } from '@/lib/articles';
import ArticleContent from '@/components/articles/ArticleContent';

interface ArticlePageProps {
  params: Promise<{
    folder: string;
    slug: string;
  }>;
}

// 所有文章都公開，建置時全部產生成靜態頁
export async function generateStaticParams() {
  return getAllArticlePaths(false);
}

export const dynamicParams = false;

export async function generateMetadata({ params }: ArticlePageProps): Promise<Metadata> {
  const { folder, slug } = await params;
  const article = getArticle(folder, slug);
  if (!article) return {};
  const { title, description, tags } = article.metadata;
  const url = `/articles/${folder}/${slug}`;
  return {
    title,
    description,
    keywords: tags,
    alternates: { canonical: url },
    openGraph: { type: 'article', title, description, url, siteName: 'Stack', locale: 'zh_TW' },
  };
}

export default async function ArticlePage({ params }: ArticlePageProps) {
  const { folder, slug } = await params;
  const article = getArticle(folder, slug);
  if (!article || article.metadata.draft) {
    notFound();
  }

  return (
    <ArticleContent
      metadata={article.metadata}
      content={article.content}
      navigation={getGlobalArticleNavigation(folder, slug)}
      slug={`${folder}/${slug}`}
    />
  );
}
