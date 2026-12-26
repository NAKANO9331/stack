"use client";

import React, { useEffect, useState } from 'react';

interface TocItem {
  id: string;
  text: string;
  level: number;
}

interface TableOfContentsProps {
  /** 由伺服器端渲染時收集，與內文的標題 id 一致 */
  headings: TocItem[];
}

/**
 * 寬螢幕：固定在右側並標示目前段落；窄螢幕：在文章上方可展開。
 * 版面由 ArticleContent.css 的 .toc 控制。
 */
const TableOfContents: React.FC<TableOfContentsProps> = ({ headings }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [activeId, setActiveId] = useState<string | null>(null);

  // 只列出 h1–h3，太細的層級會讓目錄過長
  const items = headings.filter((h) => h.level <= 3);
  const minLevel = Math.min(...items.map((h) => h.level));

  // 目前段落 = 最後一個已捲過視窗上緣的標題
  useEffect(() => {
    const targets = items
      .map((h) => document.getElementById(h.id))
      .filter((el): el is HTMLElement => !!el);
    if (targets.length === 0) return;
    const scroller = targets[0].closest('.article-page') ?? window;

    let frame = 0;
    const update = () => {
      frame = 0;
      let current: string | null = null;
      for (const el of targets) {
        if (el.getBoundingClientRect().top > 140) break;
        current = el.id;
      }
      setActiveId(current);
    };
    const onScroll = () => {
      if (!frame) frame = requestAnimationFrame(update);
    };
    update();
    scroller.addEventListener('scroll', onScroll, { passive: true });
    return () => {
      scroller.removeEventListener('scroll', onScroll);
      cancelAnimationFrame(frame);
    };
    // headings 來自伺服器，內容固定
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [headings]);

  if (items.length === 0) {
    return null;
  }

  const handleClick = (event: React.MouseEvent, id: string) => {
    event.preventDefault();
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    history.replaceState(null, '', `#${id}`);
    setActiveId(id);
    setIsOpen(false);
  };

  return (
    <nav className="toc" aria-label="文章目錄" data-open={isOpen}>
      <button
        type="button"
        className="toc-toggle"
        aria-expanded={isOpen}
        onClick={() => setIsOpen((v) => !v)}
      >
        <span>目錄</span>
        <span className="toc-count">{items.length}</span>
        <span className="toc-chevron" aria-hidden>▾</span>
      </button>
      <p className="toc-title">本頁內容</p>
      <ol className="toc-list">
        {items.map((item) => (
          <li key={item.id} style={{ paddingLeft: `${(item.level - minLevel) * 12}px` }}>
            <a
              href={`#${item.id}`}
              onClick={(e) => handleClick(e, item.id)}
              aria-current={activeId === item.id ? 'location' : undefined}
            >
              {item.text}
            </a>
          </li>
        ))}
      </ol>
    </nav>
  );
};

export default TableOfContents;
