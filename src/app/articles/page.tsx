import type { Metadata } from 'next';
import Link from 'next/link';
import { getArticleTree } from '@/lib/articles';
import '@/components/articles/ArticleContent.css';

export const metadata: Metadata = {
  title: '學習・文章',
  description: '資料結構與演算法的完整說明，依章節排列。',
};

/** 學習模組「文章」分頁的首頁：章節一覽。章內的文章列表、文章本身各自有頁面（左側欄可直接前往）。 */
export default function ArticlesIndexPage() {
  const chapters = getArticleTree(false);

  return (
    <div className="article-page">
      <div className="article-layout">
        <div className="article-main">
          <header className="article-header">
            <p className="article-kicker">學習・文章</p>
            <h1>資料結構與演算法</h1>
            <p className="article-lede">
              從複雜度、基本資料結構到各種演算法，依章節完整說明觀念與實作。課程教你看到題目時該想到哪個技巧，文章補齊背後的原理；兩邊可以對照著讀。
            </p>
          </header>

          {chapters.length === 0 ? (
            <p className="article-empty">目前沒有文章。</p>
          ) : (
            <ol className="article-list">
              {chapters.map((chapter, index) => (
                <li key={chapter.path}>
                  <Link href={chapter.path} className="article-list-item">
                    <span className="article-list-index">{String(index + 1).padStart(2, '0')}</span>
                    <span className="article-list-body">
                      <span className="article-list-title">{chapter.title}</span>
                      <span className="article-list-desc">{chapter.children?.length ?? 0} 篇</span>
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
}
