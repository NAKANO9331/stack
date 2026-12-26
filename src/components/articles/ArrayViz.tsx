'use client';

import { useEffect, useState } from 'react';
import type { ArrayScenario } from '@/data/articles/array/types';
import './graphviz.css';
import './arrayviz.css';

const STEP_DELAY_MS = 1300;

/**
 * 陣列／表格演算法的逐步演示（滑動視窗、雙指標、二分搜尋、單調堆疊、DP 表格…）。
 * 步驟由 Python 真的執行演算法後存下（scripts/generate/gen_array_viz.py），這裡只負責播放。
 * 外框、說明文字、面板、控制列沿用圖演示（graphviz.css）的樣式。
 */
export default function ArrayViz({ scenario }: { scenario: ArrayScenario }) {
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
  const go = (i: number) => {
    setPlaying(false);
    setIndex(Math.max(0, Math.min(last, i)));
  };
  const togglePlay = () => {
    if (playing) return setPlaying(false);
    if (index >= last) setIndex(0);
    setPlaying(true);
  };

  const oneRow = step.cells.length === 1;
  const pointersAt = (r: number, c: number) => step.ptr.filter((p) => p.r === r && p.c === c).map((p) => p.name);

  return (
    <figure className="gv av">
      <figcaption className="gv-head">
        <span className="gv-title">{scenario.title}</span>
        {scenario.hint && <span className="gv-hint">{scenario.hint}</span>}
      </figcaption>

      <div className="av-scroll">
        <table className={`av-table${oneRow ? ' is-row' : ''}`} aria-label={`${scenario.title}：${step.t}`}>
          {scenario.colLabels && (
            <thead>
              <tr>
                {scenario.rowLabels && <th />}
                {scenario.colLabels.map((l, c) => (
                  <th key={c} scope="col">
                    {l}
                  </th>
                ))}
              </tr>
            </thead>
          )}
          <tbody>
            {step.cells.map((row, r) => (
              <tr key={r}>
                {scenario.rowLabels && <th scope="row">{scenario.rowLabels[r]}</th>}
                {row.map((cell, c) => {
                  const cls = step.c[`${r},${c}`];
                  const ptrs = pointersAt(r, c);
                  return (
                    <td key={c} className={cls ? `is-${cls}` : undefined}>
                      <span className="av-val">{cell}</span>
                      {ptrs.length > 0 && <span className="av-ptr">{ptrs.join(' ')}</span>}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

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
            ) : null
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
