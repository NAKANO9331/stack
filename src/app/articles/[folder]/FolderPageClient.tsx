"use client";

import React from 'react';
import ArticleListContent from '@/components/articles/ArticleListContent';
import { ArticleSummary } from '@/lib/articles';

interface FolderPageClientProps {
  folderTitle: string;
  folderDescription: string;
  articles: ArticleSummary[];
  folder: string;
}

const FolderPageClient: React.FC<FolderPageClientProps> = ({
  folderTitle,
  folderDescription,
  articles,
  folder
}) => {
  return (
    <ArticleListContent
      folderTitle={folderTitle}
      folderDescription={folderDescription}
      articles={articles}
      folder={folder}
    />
  );
};

export default FolderPageClient;
