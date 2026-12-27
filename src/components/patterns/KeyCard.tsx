import type { Pattern } from '@/data/patterns';

/** 解題關鍵卡：核心概念、觸發訊號、要維護的狀態、不變量、適用前提 */
export default function KeyCard({ pattern }: { pattern: Pattern }) {
  return (
    <section className="pt-keycard" aria-labelledby="keycard-label">
      <p className="pt-label" id="keycard-label">
        核心概念
      </p>
      <p className="pt-key">{pattern.oneLiner}</p>
      <div className="pt-facts">
        <div>
          <h3>適用訊號</h3>
          <ul>
            {pattern.signals.map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ul>
        </div>
        <div>
          <h3>要維護的狀態</h3>
          <p>{pattern.state}</p>
          <h3>不變量</h3>
          <p>{pattern.invariant}</p>
          <h3>適用前提</h3>
          <p>{pattern.requires}</p>
        </div>
      </div>
    </section>
  );
}
