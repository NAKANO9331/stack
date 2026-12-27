import type { Metadata } from 'next';
import { getArticlesByFolder, parseMarkdownFile } from '@/lib/articles';
import { notFound } from 'next/navigation';
import { getServerSession } from 'next-auth/next';
import { authOptions } from '@/lib/auth';
import { isAdmin } from '@/lib/syncPolicy';
import fs from 'fs';
import path from 'path';
import FolderPageClient from './FolderPageClient';

interface FolderPageProps {
  params: Promise<{
    folder: string;
  }>;
}

function folderInfo(folder: string) {
  const configPath = path.join(process.cwd(), 'src', 'content', 'articles', folder, 'Config.md');
  if (!/^[\w-]+$/.test(folder) || !fs.existsSync(configPath)) return { title: folder, description: '' };
  const { metadata } = parseMarkdownFile(configPath);
  return { title: metadata.title || folder, description: metadata.description || '' };
}

export async function generateMetadata({ params }: FolderPageProps): Promise<Metadata> {
  const { folder } = await params;
  const { title, description } = folderInfo(folder);
  return { title, description: description || undefined, alternates: { canonical: `/articles/${folder}` } };
}

export default async function FolderPage({ params }: FolderPageProps) {
  const { folder } = await params;

  // 檢查資料夾是否存在
  if (!/^[\w-]+$/.test(folder)) notFound();
  const folderPath = path.join(process.cwd(), 'src', 'content', 'articles', folder);
  if (!fs.existsSync(folderPath) || !fs.statSync(folderPath).isDirectory()) {
    notFound();
  }

  // 檢查是否為 admin
  let userEmail: string | undefined;
  try {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const session = await getServerSession(authOptions) as any;
    userEmail = session?.user?.email;
  } catch (error) {
    console.warn('Failed to get session, assuming non-admin user:', error);
    userEmail = undefined;
  }
  const includeDrafts = isAdmin(userEmail);

  // 只把列表需要的欄位傳給 client，內文不放進 payload，減少傳輸量
  const articles = getArticlesByFolder(folder, includeDrafts).map(({ slug, metadata }) => ({
    slug,
    metadata: {
      title: metadata.title,
      description: metadata.description,
      tags: metadata.tags,
    },
  }));

  const { title: folderTitle, description: folderDescription } = folderInfo(folder);

  return (
    <FolderPageClient
      folderTitle={folderTitle}
      folderDescription={folderDescription}
      articles={articles}
      folder={folder}
    />
  );
}
