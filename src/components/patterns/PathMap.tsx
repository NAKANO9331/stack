'use client';

import Link from 'next/link';
import { useMemo } from 'react';
import { useLayout } from '@/contexts/LayoutContext';
import { completedKeys } from '@/lib/patterns/progress';

export interface PathLessonView {
  id: string;
  title: string;
  oneLiner: string;
  /** 這一課題單裡每題的進度鍵（`${topicId}:${題目 id}`） */
  keys: string[];
}

export interface PathNodeView {
  id: string;
  /** 有課程的節點才有：對應 /patterns/topic/<topic> */
  topic?: string;
  title: string;
  why: string;
  /** 先修的節點名稱 */
  after: string[];
  lessons: PathLessonView[];
  fallback?: { label: string; href: string };
}

export interface PathStageView {
  id: string;
  title: string;
  summary: string;
  nodes: PathNodeView[];
}

/**
 * 學習路線圖：依階段排列，標出先修、各課進度，並指出「接下來學哪一課」。
 * 進度與刷題頁共用同一份（LayoutContext），這裡只讀不寫。
 */
export default function PathMap({ stages }: { stages: PathStageView[] }) {
  const { topicProgress, progressReady } = useLayout();
  const done = useMemo(() => completedKeys(topicProgress), [topicProgress]);

  const finishedOf = (lesson: PathLessonView) => lesson.keys.filter((k) => done.has(k)).length;

  // 接下來學：路線順序裡第一個還沒全部完成的課；全部完成就沒有
  const all = stages.flatMap((s) => s.nodes.flatMap((n) => n.lessons));
  const nextLesson = progressReady ? all.find((l) => l.keys.length > 0 && finishedOf(l) < l.keys.length) : undefined;
  const started = progressReady && all.some((l) => finishedOf(l) > 0);

  return (
    <div className="pt-path">
      {progressReady && (
        <div className="pt-path-next" role="status">
          {nextLesson ? (
            <>
              <span>{started ? '接下來學：' : '從這裡開始：'}</span>
              <Link href={`/patterns/${nextLesson.id}`}>{nextLesson.title}</Link>
            </>
          ) : (
            <span>目前上線的課程題單都完成了。</span>
          )}
        </div>
      )}

      <ol className="pt-stages">
        {stages.map((stage) => (
          <li className="pt-stage" key={stage.id}>
            <h3>{stage.title}</h3>
            <p className="pt-stage-sum">{stage.summary}</p>
            <ul className="pt-nodes">
              {stage.nodes.map((node) => {
                const ready = node.lessons.length > 0;
                return (
                  <li className={`pt-node${ready ? ' ready' : ' planned'}`} key={node.id}>
                    <div className="pt-node-head">
                      <span className="pt-node-title">
                        {node.topic ? <Link href={`/patterns/topic/${node.topic}`}>{node.title}</Link> : node.title}
                      </span>
                      <span className={`pt-node-tag${ready ? ' ready' : ''}`}>{ready ? '可學習' : '規劃中'}</span>
                    </div>
                    <p className="pt-node-why">{node.why}</p>
                    {node.after.length > 0 && <p className="pt-node-after">先學：{node.after.join('、')}</p>}
                    {ready ? (
                      <ul className="pt-lessons">
                        {node.lessons.map((lesson, i) => {
                          const fin = finishedOf(lesson);
                          const full = lesson.keys.length > 0 && fin === lesson.keys.length;
                          return (
                            <li key={lesson.id}>
                              <Link href={`/patterns/${lesson.id}`} className={full ? 'is-full' : undefined}>
                                <span className="pt-lesson-no">{i + 1}</span>
                                <span className="pt-lesson-title">{lesson.title}</span>
                                <span className="pt-lesson-prog">
                                  {progressReady ? `${fin} / ${lesson.keys.length}` : `${lesson.keys.length} 題`}
                                </span>
                              </Link>
                            </li>
                          );
                        })}
                      </ul>
                    ) : (
                      node.fallback && (
                        <p className="pt-node-fallback">
                          還沒有課程，先看：<Link href={node.fallback.href}>{node.fallback.label}</Link>
                        </p>
                      )
                    )}
                  </li>
                );
              })}
            </ul>
          </li>
        ))}
      </ol>
    </div>
  );
}
