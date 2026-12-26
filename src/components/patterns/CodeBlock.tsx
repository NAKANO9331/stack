import Markdown from 'react-markdown';
import rehypeHighlight from 'rehype-highlight';
import 'highlight.js/styles/github.css';
import '@/components/articles/ArticleContent.css';
import CopyButton from '@/components/articles/CopyButton';

const LANG_LABEL = { python: 'Python', cpp: 'C++' } as const;

/**
 * 伺服器端的程式碼區塊：沿用文章頁同一套樣式（.code-block）與語法高亮，
 * 這樣課程頁的程式碼看起來和文章裡的一致。
 */
export default function CodeBlock({ code, lang }: { code: string; lang: keyof typeof LANG_LABEL }) {
  const rendered = Markdown({
    children: '```' + lang + '\n' + code.replace(/\n$/, '') + '\n```',
    rehypePlugins: [rehypeHighlight],
    components: {
      pre: ({ children }) => (
        <figure className="code-block">
          <figcaption>
            <span className="code-lang">{LANG_LABEL[lang]}</span>
            <CopyButton code={code} />
          </figcaption>
          <pre>{children}</pre>
        </figure>
      ),
    },
  });
  return <>{rendered}</>;
}
