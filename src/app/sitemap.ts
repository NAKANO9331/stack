import fs from 'node:fs';
import path from 'node:path';
import type { MetadataRoute } from 'next';
import { allPatterns } from '@/data/patterns';
import { SITE_URL } from '@/lib/site';

interface TreeNode { path: string; children?: TreeNode[] }

/** 首頁、技巧課程與所有已發布的文章；文章來源是建置前產生的 public/article-tree.json（不含草稿） */
export default function sitemap(): MetadataRoute.Sitemap {
  const file = path.join(process.cwd(), 'public', 'article-tree.json');
  const tree = JSON.parse(fs.readFileSync(file, 'utf-8')) as TreeNode[];
  const articles = tree.flatMap((folder) => folder.children ?? []);
  const pages = ['/', '/today', '/patterns', '/patterns/recognizer', '/articles', ...allPatterns.map((p) => `/patterns/${p.id}`)];
  return [...pages, ...articles.map((a) => a.path)].map((p) => ({ url: `${SITE_URL}${p}` }));
}
