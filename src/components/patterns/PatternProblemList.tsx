'use client';

import { useCallback, useMemo } from 'react';
import { useLayout } from '@/contexts/LayoutContext';
import type { ProblemRole, ResolvedProblem } from '@/data/patterns';
import { completedKeys, progressKey, setCompleted } from '@/lib/patterns/progress';
import type { TopicProgress } from '@/types';
import ProblemListTags from '@/components/ProblemListTags';

const ROLES: { role: ProblemRole; title: string; sub: string }[] = [
  { role: 'example', title: '例題', sub: '先看這幾題：它們示範了模板怎麼套用，上方的差異對照表就是在比較它們。' },
  { role: 'practice', title: '練習', sub: '同一個模板，換個條件或換一種包裝，自己動手寫。' },
  { role: 'challenge', title: '挑戰', sub: '需要在模板上再加一個技巧，或先把題目轉換成這個技巧能處理的形狀。' },
];

/** 練習題單：依角色分組，完成狀態與刷題頁共用同一份進度 */
export default function PatternProblemList({ problems }: { problems: ResolvedProblem[] }) {
  const { topicProgress, setTopicProgress, progressReady } = useLayout();

  const done = useMemo(() => completedKeys(topicProgress), [topicProgress]);

  const toggle = useCallback(
    (problem: ResolvedProblem, isDone: boolean) =>
      setTopicProgress((prev: TopicProgress[]) => setCompleted(prev, problem.topicId, problem.id, !isDone)),
    [setTopicProgress]
  );

  const finished = problems.filter((p) => done.has(progressKey(p.topicId, p.id))).length;

  return (
    <div>
      <p className="pt-progress" aria-live="polite">
        {progressReady ? `已完成 ${finished} / ${problems.length} 題` : '正在載入你的進度…'}
      </p>
      {ROLES.map(({ role, title, sub }) => {
        const list = problems.filter((p) => p.role === role);
        if (list.length === 0) return null;
        return (
          <section className="pt-role" key={role} aria-label={title}>
            <h3>
              {title}（{list.length}）
            </h3>
            <p className="pt-role-sub">{sub}</p>
            <ul className="pt-plist">
              {list.map((p) => {
                const isDone = done.has(progressKey(p.topicId, p.id));
                return (
                  <li key={p.number} className={`pt-problem${isDone ? ' done' : ''}`}>
                    <input
                      type="checkbox"
                      checked={isDone}
                      disabled={!progressReady}
                      onChange={() => toggle(p, isDone)}
                      aria-label={`標記 LC ${p.number} ${p.title} 為已完成`}
                    />
                    <div>
                      <div className="pt-ptitle">
                        <span className="pt-pnum">LC {p.number}</span>
                        <a href={p.url} target="_blank" rel="noopener noreferrer">
                          {p.title}
                        </a>
                        {p.difficulty ? <span className="pt-badge">難度分 {p.difficulty}</span> : null}
                        {p.isPremium ? <span className="pt-badge premium">Premium</span> : null}
                        <ProblemListTags number={p.number} />
                      </div>
                      {p.note && <p className="pt-pnote">{p.note}</p>}
                    </div>
                  </li>
                );
              })}
            </ul>
          </section>
        );
      })}
    </div>
  );
}
