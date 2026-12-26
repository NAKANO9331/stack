import Link from 'next/link';
import type { PatternTopicWithPatterns } from '@/data/patterns';

/** 同一主題各技巧的對照（欄位由主題定義），目前頁面的技巧會被標出來 */
export default function CompareTable({
  topic,
  currentId,
}: {
  topic: PatternTopicWithPatterns;
  currentId?: string;
}) {
  const title = (id: string) => topic.patterns.find((p) => p.id === id)?.title ?? id;
  return (
    <div className="pt-table-wrap">
      <table className="pt-table narrow">
        <thead>
          <tr>
            <th scope="col">技巧</th>
            {topic.compareColumns.map((c) => (
              <th key={c.key} scope="col">
                {c.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {topic.compare.map((row) => (
            <tr key={row.pattern} className={row.pattern === currentId ? 'is-current' : undefined}>
              <th scope="row">
                {row.pattern === currentId ? (
                  title(row.pattern)
                ) : (
                  <Link href={`/patterns/${row.pattern}`}>{title(row.pattern)}</Link>
                )}
              </th>
              {topic.compareColumns.map((c) => (
                <td key={c.key}>{row.cells[c.key]}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
