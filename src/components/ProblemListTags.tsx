import React from 'react';
import { problemListTags } from '@/lib/problemLists';

/** 題目所屬的常見題單（最多 3 個），例如 Hot 100、LeetCode 75 */
export default function ProblemListTags({ number, className }: { number: number | string; className?: string }) {
  const tags = problemListTags(number);
  if (tags.length === 0) return null;
  return (
    <span className={`plist-tags${className ? ` ${className}` : ''}`}>
      {tags.map((t) => (
        <span key={t.id} className="plist-tag" title={t.name}>
          <span className="plist-dot" style={{ background: t.color }} aria-hidden="true" />
          {t.label}
        </span>
      ))}
    </span>
  );
}
