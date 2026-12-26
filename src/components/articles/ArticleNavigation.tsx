import React from 'react';
import Link from 'next/link';
import { ArticleNavigation as ArticleNavigationType } from '@/lib/articles';

interface ArticleNavigationProps {
  navigation: ArticleNavigationType;
}

/** 上一篇／下一篇；樣式見 ArticleContent.css 的 .article-pager */
const ArticleNavigation: React.FC<ArticleNavigationProps> = ({ navigation }) => {
  if (!navigation.prev && !navigation.next) {
    return null;
  }

  return (
    <nav className="article-pager" aria-label="文章導覽">
      {navigation.prev ? (
        <Link href={navigation.prev.path} className="pager-link">
          <span className="pager-label">← 上一篇</span>
          <span className="pager-title">{navigation.prev.title}</span>
        </Link>
      ) : (
        <span />
      )}
      {navigation.next ? (
        <Link href={navigation.next.path} className="pager-link pager-next">
          <span className="pager-label">下一篇 →</span>
          <span className="pager-title">{navigation.next.title}</span>
        </Link>
      ) : (
        <span />
      )}
    </nav>
  );
};

export default ArticleNavigation;
