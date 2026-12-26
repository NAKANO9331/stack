import React from 'react';
import Markdown, { type Components } from 'react-markdown';
import remarkCjkFriendly from 'remark-cjk-friendly';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import rehypeHighlight from 'rehype-highlight';
import rehypeRaw from 'rehype-raw';
import rehypeKatex from 'rehype-katex';
import 'highlight.js/styles/github.css';
import 'katex/dist/katex.min.css';
import './ArticleContent.css';
import { ArticleMetadata, ArticleNavigation } from '@/lib/articles';
import ArticleNavigationComponent from './ArticleNavigation';
import TableOfContents from './TableOfContents';
import CopyButton from './CopyButton';
import rehypeHeadingIds, { type Heading } from '@/lib/rehypeHeadingIds';
import ArticleComments from './ArticleComments';
import GraphViz from './articles/GraphViz';
import { graphScenarios } from '@/data/articles/graph';
import ArrayViz from './articles/ArrayViz';
import { arrayScenarios } from '@/data/articles/array';

interface ArticleContentProps {
  metadata: ArticleMetadata;
  content: string;
  navigation?: ArticleNavigation;
  slug?: string;
}

/** 取出程式碼區塊的純文字（給複製按鈕用） */
function textOf(node: React.ReactNode): string {
  if (typeof node === 'string') return node;
  if (typeof node === 'number') return String(node);
  if (Array.isArray(node)) return node.map(textOf).join('');
  if (React.isValidElement(node)) {
    return textOf((node.props as { children?: React.ReactNode }).children);
  }
  return '';
}

const LANGUAGE_NAMES: Record<string, string> = {
  cpp: 'C++', c: 'C', py: 'Python', python: 'Python', java: 'Java', go: 'Go',
  js: 'JavaScript', javascript: 'JavaScript', ts: 'TypeScript', typescript: 'TypeScript',
  cs: 'C#', csharp: 'C#', rust: 'Rust', rs: 'Rust', kotlin: 'Kotlin', swift: 'Swift',
  sql: 'SQL', bash: 'Shell', sh: 'Shell', json: 'JSON', text: 'Text', plaintext: 'Text',
};

/**
 * 伺服器端元件：Markdown 在伺服器轉成 HTML，瀏覽器不需要下載
 * react-markdown / KaTeX / highlight.js，也不會有 hydration 不一致的問題。
 * 樣式見 ArticleContent.css。
 */
const ArticleContent: React.FC<ArticleContentProps> = ({ metadata, content, navigation, slug }) => {
  const headings: Heading[] = [];
  // 直接呼叫（而非 <Markdown />），才能在渲染目錄前取得標題清單
  const rendered = Markdown({
    // 頁首已經用 metadata.title 顯示標題，拿掉內文開頭重複的一級標題（一頁只有一個 h1）
    children: content.replace(/^\s*# .+\r?\n/, ''),
    // remarkCjkFriendly：讓「**重點（說明）**後面接中文」也能正確變成粗體
    remarkPlugins: [remarkCjkFriendly, remarkGfm, remarkMath],
    rehypePlugins: [rehypeHighlight, rehypeRaw, [rehypeHeadingIds, { headings }], rehypeKatex],
    components: {
      a: ({ href, children }) => {
        const external = href?.startsWith('http');
        return (
          <a
            href={href}
            target={external ? '_blank' : undefined}
            rel={external ? 'noopener noreferrer' : undefined}
          >
            {children}
          </a>
        );
      },
      pre: ({ children }) => {
        const code = React.Children.toArray(children).find(
          (child): child is React.ReactElement<{ className?: string; children?: React.ReactNode }> =>
            React.isValidElement(child) && child.type === 'code'
        );
        const lang = /language-([\w+#-]+)/.exec(code?.props.className ?? '')?.[1]?.toLowerCase();
        return (
          <figure className="code-block">
            <figcaption>
              <span className="code-lang">{lang ? LANGUAGE_NAMES[lang] ?? lang : 'Code'}</span>
              <CopyButton code={textOf(code ? code.props.children : children)} />
            </figcaption>
            <pre>{children}</pre>
          </figure>
        );
      },
      // 單獨一行的 <graph-viz>／<array-viz> 會被 Markdown 包在 <p> 裡，
      // 但演示是 <figure>，放在 <p> 裡是不合法的 HTML，瀏覽器會拆開而造成 hydration 錯誤，所以拿掉外層的 <p>
      p: ({ node, children }) => {
        const kids = (node?.children ?? []).filter(
          (c) => !(c.type === 'text' && !c.value.trim())
        );
        const onlyViz =
          kids.length > 0 &&
          kids.every((c) => c.type === 'element' && (c.tagName === 'graph-viz' || c.tagName === 'array-viz'));
        return onlyViz ? <>{children}</> : <p>{children}</p>;
      },
      table: ({ children }) => (
        <div className="table-wrap">
          <table>{children}</table>
        </div>
      ),
      // 文章裡寫 <graph-viz data-id="dijkstra"></graph-viz> 就會換成圖演算法的逐步演示。
      // 只把用到的那一份資料傳給瀏覽器；id 對不到時不顯示（tests/articles 會檢查每個 id 都存在）。
      'graph-viz': (props: { 'data-id'?: string }) => {
        const scenario = graphScenarios[props['data-id'] ?? ''];
        return scenario ? <GraphViz scenario={scenario} /> : null;
      },
      // <array-viz data-id="window-fixed"></array-viz>：陣列／表格演算法的逐步演示
      'array-viz': (props: { 'data-id'?: string }) => {
        const scenario = arrayScenarios[props['data-id'] ?? ''];
        return scenario ? <ArrayViz scenario={scenario} /> : null;
      },
    } as Components,
  });

  const [folder] = (slug ?? '').split('/');

  return (
    <div className="article-page">
      <div className="article-layout">
        <article className="article-main">
          <header className="article-header">
            {folder && <p className="article-kicker">第 {Number(folder)} 章</p>}
            <h1>{metadata.title}</h1>
            {metadata.description && <p className="article-lede">{metadata.description}</p>}

            {metadata.date && (
              <p className="article-meta">
                <time dateTime={metadata.date}>{metadata.date}</time>
              </p>
            )}

            {metadata.tags && metadata.tags.length > 0 && (
              <ul className="article-tags">
                {metadata.tags.map(tag => (
                  <li key={tag}>{tag}</li>
                ))}
              </ul>
            )}
          </header>

          <div className="article-body">{rendered}</div>

          {navigation && <ArticleNavigationComponent navigation={navigation} />}

          <ArticleComments articleSlug={slug || ''} articleTitle={metadata.title} />
        </article>

        <TableOfContents headings={headings} />
      </div>
    </div>
  );
};

export default ArticleContent;
