'use client';

import Link from 'next/link';
import { useMemo } from 'react';
import { useLayout } from '@/contexts/LayoutContext';
import { completedKeys } from '@/lib/patterns/progress';

export interface TopicLessonView {
  id: string;
  title: string;
  oneLiner: string;
  counts: { example: number; practice: number; challenge: number };
  /** 題單裡每題的進度鍵（`${topicId}:${題目 id}`） */
  keys: string[];
}

/** 主題頁的課程卡片：每課的一句話關鍵、題數，以及自己的完成進度 */
export default function TopicLessonList({ lessons }: { lessons: TopicLessonView[] }) {
  const { topicProgress, progressReady } = useLayout();
  const done = useMemo(() => completedKeys(topicProgress), [topicProgress]);

  return (
    <div className="pt-cards">
      {lessons.map((l, i) => {
        const fin = l.keys.filter((k) => done.has(k)).length;
        return (
          <Link className="pt-card" href={`/patterns/${l.id}`} key={l.id}>
            <h3>
              {i + 1}. {l.title}
            </h3>
            <p>{l.oneLiner}</p>
            <p className="pt-card-meta">
              {l.keys.length} 題：例題 {l.counts.example}・練習 {l.counts.practice}・挑戰 {l.counts.challenge}
              {progressReady && l.keys.length > 0 && (
                <span className={`pt-card-prog${fin === l.keys.length ? ' is-full' : ''}`}>
                  　已完成 {fin} / {l.keys.length}
                </span>
              )}
            </p>
          </Link>
        );
      })}
    </div>
  );
}
