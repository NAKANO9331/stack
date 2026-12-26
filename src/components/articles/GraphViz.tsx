'use client';

import { useEffect, useId, useState } from 'react';
import type { GraphEdge, GraphNode, GraphScenario } from '@/data/articles/graph/types';
import './graphviz.css';

const STEP_DELAY_MS = 1400;
const R = 4.2; // 節點半徑（座標單位）
const ARROW_COLORS = { '': '#8e8e93', tree: '#0071e3', act: '#ff9f0a', rej: '#c7c7cc' } as const;

interface Geometry {
  d: string;
  lx: number;
  ly: number;
}

/** 邊的路徑與文字位置。有反向邊時畫成彎的，避免兩條線疊在一起。 */
function geometry(e: GraphEdge, nodes: Map<string, GraphNode>, directed: boolean, curved: boolean): Geometry {
  const a = nodes.get(e.u)!;
  const b = nodes.get(e.v)!;
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const len = Math.hypot(dx, dy) || 1;
  const ux = dx / len;
  const uy = dy / len;
  const px = -uy;
  const py = ux;
  const sx = a.x + ux * R;
  const sy = a.y + uy * R;
  const tail = R + (directed ? 1.6 : 0);
  const tx = b.x - ux * tail;
  const ty = b.y - uy * tail;
  if (curved) {
    const cx = (a.x + b.x) / 2 + px * 9;
    const cy = (a.y + b.y) / 2 + py * 9;
    return { d: `M${sx} ${sy} Q${cx} ${cy} ${tx} ${ty}`, lx: 0.25 * sx + 0.5 * cx + 0.25 * tx, ly: 0.25 * sy + 0.5 * cy + 0.25 * ty };
  }
  // 有向圖的文字靠近起點（t=0.34），交叉的邊才不會把文字疊在同一點；無向圖放中間
  const t = directed ? 0.34 : 0.5;
  return { d: `M${sx} ${sy} L${tx} ${ty}`, lx: a.x + dx * t + px * 2.6, ly: a.y + dy * t + py * 2.6 };
}

/** 節點標籤預設放在正下方；只有下方被邊擋住時，才換到比較空的位置（右下、左下、右、左、上）。 */
const ALT_DIRS = [45, 135, 0, 180, 270]; // 度數，90 = 正下方

function labelPosition(n: GraphNode, edges: GraphEdge[], nodes: Map<string, GraphNode>, text: string) {
  const angles: number[] = [];
  for (const e of edges) {
    const other = e.u === n.id ? nodes.get(e.v) : e.v === n.id ? nodes.get(e.u) : undefined;
    if (other) angles.push((Math.atan2(other.y - n.y, other.x - n.x) * 180) / Math.PI);
  }
  const gap = (a: number, b: number) => {
    const d = Math.abs(a - b) % 360;
    return d > 180 ? 360 - d : d;
  };
  const clearance = (dir: number) => (angles.length ? Math.min(...angles.map((a) => gap(a, dir))) : 360);
  const half = text.length * 0.7 + 0.8; // 文字寬度的一半（座標單位，粗估）
  const at = (dir: number) => {
    const rad = (dir * Math.PI) / 180;
    return {
      x: n.x + Math.cos(rad) * (R + 0.8 + half * Math.abs(Math.cos(rad))),
      y: n.y + Math.sin(rad) * (R + 3.2 * Math.abs(Math.sin(rad)) + 0.6),
    };
  };
  const inside = (p: { x: number }) => p.x >= half + 1 && p.x <= 99 - half;

  if (clearance(90) >= 38 && inside(at(90))) return at(90);
  let best = 90;
  let bestScore = -1;
  for (const d of ALT_DIRS) {
    if (!inside(at(d))) continue;
    const score = clearance(d);
    if (score > bestScore) {
      bestScore = score;
      best = d;
    }
  }
  const p = at(best);
  return { x: Math.max(half + 1, Math.min(99 - half, p.x)), y: p.y };
}

/**
 * 圖演算法的逐步演示。步驟由 Python 真的執行演算法後存下（scripts/generate/gen_graph_viz.py），
 * 這裡只負責播放：節點／邊的狀態、標籤、佇列／堆疊等資料結構與說明文字。
 */
export default function GraphViz({ scenario }: { scenario: GraphScenario }) {
  const uid = useId().replace(/:/g, '');
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const last = scenario.steps.length - 1;

  useEffect(() => {
    if (!playing) return;
    if (index >= last) {
      setPlaying(false);
      return;
    }
    const timer = setTimeout(() => setIndex((i) => Math.min(i + 1, last)), STEP_DELAY_MS);
    return () => clearTimeout(timer);
  }, [playing, index, last]);

  const step = scenario.steps[index];
  const nodes = new Map(scenario.nodes.map((n) => [n.id, n]));
  const pairs = new Set(scenario.edges.map((e) => `${e.u}>${e.v}`));

  const go = (i: number) => {
    setPlaying(false);
    setIndex(Math.max(0, Math.min(last, i)));
  };
  const togglePlay = () => {
    if (playing) return setPlaying(false);
    if (index >= last) setIndex(0);
    setPlaying(true);
  };

  return (
    <figure className="gv">
      <figcaption className="gv-head">
        <span className="gv-title">{scenario.title}</span>
        {scenario.hint && <span className="gv-hint">{scenario.hint}</span>}
      </figcaption>

      <svg className="gv-svg" viewBox="0 -3 100 66" role="img" aria-label={`${scenario.title}：${step.t}`}>
        {scenario.directed && (
          <defs>
            {Object.entries(ARROW_COLORS).map(([k, color]) => (
              <marker key={k} id={`${uid}-a${k}`} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto-start-reverse">
                <path d="M1 1 L9 5 L1 9 z" fill={color} />
              </marker>
            ))}
          </defs>
        )}

        {scenario.edges.map((e, i) => {
          const cls = step.e[String(i)] ?? '';
          const curved = scenario.directed && pairs.has(`${e.v}>${e.u}`);
          const g = geometry(e, nodes, scenario.directed, curved);
          const text = step.el[String(i)] ?? (scenario.weighted ? String(e.w) : '');
          return (
            <g key={i} className={`gv-edge${cls ? ` is-${cls}` : ''}`}>
              <path d={g.d} fill="none" markerEnd={scenario.directed ? `url(#${uid}-a${cls in ARROW_COLORS ? cls : ''})` : undefined} />
              {text && (
                <text x={g.lx} y={g.ly} className="gv-w" textAnchor="middle" dominantBaseline="central">
                  {text}
                </text>
              )}
            </g>
          );
        })}

        {scenario.nodes.map((n) => {
          const cls = step.n[n.id] ?? '';
          const label = step.l[n.id];
          const lp = label ? labelPosition(n, scenario.edges, nodes, label) : null;
          return (
            <g key={n.id} className={`gv-node${cls ? ` is-${cls}` : ''}`}>
              <circle cx={n.x} cy={n.y} r={R} />
              <text x={n.x} y={n.y} className="gv-id" textAnchor="middle" dominantBaseline="central">
                {n.id}
              </text>
              {label && lp && (
                <text x={lp.x} y={lp.y} className="gv-lab" textAnchor="middle" dominantBaseline="central">
                  {label}
                </text>
              )}
            </g>
          );
        })}
      </svg>

      <p className="gv-step" aria-live="polite">
        <span className="gv-count">
          {index + 1} / {scenario.steps.length}
        </span>
        {step.t}
      </p>

      {step.p.length > 0 && (
        <div className="gv-panels">
          {step.p.map((p) =>
            'items' in p ? (
              <div className="gv-panel" key={p.name}>
                <span className="gv-panel-name">{p.name}</span>
                <span className="gv-chips">
                  {p.items.length === 0 ? (
                    <span className="gv-empty">（空）</span>
                  ) : (
                    p.items.map((it, i) => (
                      <span className="gv-chip" key={`${it}-${i}`}>
                        {it}
                      </span>
                    ))
                  )}
                </span>
              </div>
            ) : (
              <div className="gv-panel gv-panel-matrix" key={p.name}>
                <span className="gv-panel-name">{p.name}</span>
                <table className="gv-matrix">
                  <thead>
                    <tr>
                      <th />
                      {p.cols.map((c) => (
                        <th key={c}>{c}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {p.rows.map((row, r) => (
                      <tr key={r}>
                        <th>{p.cols[r]}</th>
                        {row.map((cell, c) => (
                          <td key={c} className={p.hot.some(([hr, hc]) => hr === r && hc === c) ? 'is-hot' : ''}>
                            {cell}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )
          )}
        </div>
      )}

      <div className="gv-controls">
        <button type="button" onClick={() => go(0)} disabled={index === 0} aria-label="回到第一步">
          ⏮
        </button>
        <button type="button" onClick={() => go(index - 1)} disabled={index === 0}>
          上一步
        </button>
        <button type="button" className="gv-primary" onClick={togglePlay}>
          {playing ? '暫停' : index >= last ? '重新播放' : '播放'}
        </button>
        <button type="button" onClick={() => go(index + 1)} disabled={index >= last}>
          下一步
        </button>
      </div>
    </figure>
  );
}
