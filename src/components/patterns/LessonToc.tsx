'use client';

import { useEffect, useMemo, useState } from 'react';

export interface TocItem {
  id: string;
  label: string;
  /** 所屬分區：理解／實作／練習 */
  zone: string;
}

/**
 * 本課目錄：寬螢幕時固定在右側，窄螢幕時變成頂端的橫向捲動列；
 * 依目前捲動到的區塊標出所在位置。
 */
export default function LessonToc({ items }: { items: TocItem[] }) {
  const [active, setActive] = useState(items[0]?.id ?? '');

  useEffect(() => {
    const els = items.map((i) => document.getElementById(i.id)).filter((e): e is HTMLElement => !!e);
    if (els.length === 0 || typeof IntersectionObserver === 'undefined') return;
    // 課程頁自己是捲動容器（.pt-page），不是整個視窗
    const root = els[0].closest('.pt-page');
    const io = new IntersectionObserver(
      (entries) => {
        const top = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
        if (top) setActive(top.target.id);
      },
      { root: root as Element | null, rootMargin: '0px 0px -65% 0px', threshold: 0 }
    );
    els.forEach((el) => io.observe(el));
    return () => io.disconnect();
  }, [items]);

  const zones = useMemo(() => {
    const out: { zone: string; items: TocItem[] }[] = [];
    for (const item of items) {
      const last = out[out.length - 1];
      if (last && last.zone === item.zone) last.items.push(item);
      else out.push({ zone: item.zone, items: [item] });
    }
    return out;
  }, [items]);

  return (
    <nav className="pt-toc" aria-label="本課目錄">
      <p className="pt-toc-title">本課目錄</p>
      {zones.map((z) => (
        <div className="pt-toc-zone" key={z.zone}>
          <span className="pt-toc-zlabel">{z.zone}</span>
          {z.items.map((i) => (
            <a
              key={i.id}
              href={`#${i.id}`}
              className={i.id === active ? 'is-active' : undefined}
              aria-current={i.id === active ? 'location' : undefined}
            >
              {i.label}
            </a>
          ))}
        </div>
      ))}
    </nav>
  );
}
