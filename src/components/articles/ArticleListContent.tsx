import React from 'react';
import Link from 'next/link';
import { ArticleSummary } from '@/lib/articles';
import './ArticleContent.css';

interface ArticleListContentProps {
  folderTitle: string;
  folderDescription: string;
  articles: ArticleSummary[];
  folder: string;
}

/** 資料夾的文章列表；樣式見 ArticleContent.css 的 .article-list */
const ArticleListContent: React.FC<ArticleListContentProps> = ({
  folderTitle,
  folderDescription,
  articles,
  folder
}) => {
  return (
    <div className="article-page">
      <div className="article-layout">
        <div className="article-main">
          <header className="article-header">
            <p className="article-kicker">第 {Number(folder)} 章</p>
            <h1>{folderTitle}</h1>
            {folderDescription && <p className="article-lede">{folderDescription}</p>}
          </header>

          {articles.length === 0 ? (
            <p className="article-empty">這個分類暫時沒有內容，請稍後再來查看。</p>
          ) : (
            <ol className="article-list">
              {articles.map((article, index) => (
                <li key={article.slug}>
                  <Link href={`/articles/${folder}/${article.slug}`} className="article-list-item">
                    <span className="article-list-index">{String(index + 1).padStart(2, '0')}</span>
                    <span className="article-list-body">
                      <span className="article-list-title">{article.metadata.title}</span>
                      {article.metadata.description && (
                        <span className="article-list-desc">{article.metadata.description}</span>
                      )}
                    </span>
                  </Link>
                </li>
              ))}
            </ol>
          )}
        </div>
      </div>
    </div>
  );
};

export default ArticleListContent;
