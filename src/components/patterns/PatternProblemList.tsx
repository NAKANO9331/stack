'use client';

import type { ProblemRole, ResolvedProblem } from '@/data/patterns';
import { useProblemRecords } from '@/features/journal/useJournal';
import ProblemRow from '@/features/practice/ProblemRow';

const ROLES: { role: ProblemRole; title: string; sub: string }[] = [
  { role: 'example', title: '例題', sub: '先看這幾題：它們示範了模板怎麼套用，上方的差異對照表就是在比較它們。' },
  { role: 'practice', title: '練習', sub: '同一個模板，換個條件或換一種包裝，自己動手寫。' },
  { role: 'challenge', title: '挑戰', sub: '需要在模板上再加一個技巧，或先把題目轉換成這個技巧能處理的形狀。' },
];

/** 練習題單：依角色分組，作答紀錄與刷題頁、今日頁共用 */
export default function PatternProblemList({ problems }: { problems: ResolvedProblem[] }) {
  const records = useProblemRecords();
  const finished = problems.filter((p) => records.get(p.id)?.completed).length;

  return (
    <div>
      <p className="pt-progress" aria-live="polite">
        已完成 {finished} / {problems.length} 題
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
            <ul style={{ margin: 0, padding: 0 }}>
              {list.map((p) => (
                <ProblemRow key={p.number} problem={p} hint={p.note} />
              ))}
            </ul>
          </section>
        );
      })}
    </div>
  );
}
