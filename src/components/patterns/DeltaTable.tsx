import type { ColumnDef, ResolvedProblem } from '@/data/patterns';

/**
 * 同一個模板、不同例題的差異對照：
 * 完全相同的欄位用灰色，真正不一樣的欄位用藍底標出來，一眼就看出每題只改了哪裡。
 */
export default function DeltaTable({ rows, columns }: { rows: ResolvedProblem[]; columns: ColumnDef[] }) {
  const COLUMNS = columns;
  const withDelta = rows.filter((r) => r.delta);
  if (withDelta.length < 2) return null;

  const same = new Set(
    COLUMNS.filter((c) => withDelta.every((r) => r.delta![c.key] === withDelta[0].delta![c.key])).map(
      (c) => c.key
    )
  );

  return (
    <div>
      <div className="pt-table-wrap">
        <table className="pt-table">
          <thead>
            <tr>
              <th scope="col">題目</th>
              {COLUMNS.map((c) => (
                <th key={c.key} scope="col">
                  {c.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {withDelta.map((r) => (
              <tr key={r.number}>
                <th scope="row">
                  <a href={r.url} target="_blank" rel="noopener noreferrer">
                    LC {r.number}
                  </a>
                  <div className="pt-ptitle-sub">{r.title}</div>
                </th>
                {COLUMNS.map((c) => (
                  <td key={c.key} className={`pt-mono ${same.has(c.key) ? 'same' : 'diff'}`}>
                    {r.delta![c.key]}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="pt-caption">
        {same.size > 0
          ? '灰色的欄位在這幾題完全一樣，藍底的欄位才是它們真正不同的地方。'
          : '這幾題每一欄都不一樣，差別全部集中在這幾件事。'}
      </p>
      <ul className="pt-whys">
        {withDelta
          .filter((r) => r.delta!.why)
          .map((r) => (
            <li key={r.number}>
              <strong>LC {r.number}：</strong>
              {r.delta!.why}
            </li>
          ))}
      </ul>
    </div>
  );
}
