'use client';

import { useEffect, useState } from 'react';
import type { TraceScenario } from '@/data/patterns';
import { traces } from '@/data/patterns/traces';
import type { CodeLine } from '@/lib/patterns/templateMarkers';

const STEP_DELAY_MS = 1200;

const CELL_CLASS = { a: 'in-window', b: 'is-best', x: 'pt-sv-no', hot: 'is-mid' } as const;

/**
 * 資料驅動的逐步演示：步驟事先由 Python 產生並驗證（scripts/generate/gen_traces.py、tests/patterns/test_traces.py），
 * 這裡只負責播放：格子、指標標籤、補充資訊（如堆疊的內容）與高亮的程式碼行。
 */
export default function TraceViz({ scenario: id, code }: { scenario: string; code: CodeLine[] }) {
  const scenario: TraceScenario | undefined = traces[id];
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);

  const last = scenario ? scenario.steps.length - 1 : 0;

  useEffect(() => {
    if (!playing) return;
    if (index >= last) {
      setPlaying(false);
      return;
    }
    const timer = setTimeout(() => setIndex((i) => Math.min(i + 1, last)), STEP_DELAY_MS);
    return () => clearTimeout(timer);
  }, [playing, index, last]);

  if (!scenario || scenario.steps.length === 0) return null;
  const step = scenario.steps[index];
  const phase = scenario.phases[step.phase];

  const go = (i: number) => {
    setPlaying(false);
    setIndex(Math.max(0, Math.min(last, i)));
  };
  const togglePlay = () => {
    if (playing) {
      setPlaying(false);
      return;
    }
    if (index >= last) setIndex(0);
    setPlaying(true);
  };

  const marksAt = (at: number, pos: 'top' | 'bottom') =>
    step.marks
      .filter((m) => m.at === at && (m.pos ?? 'bottom') === pos)
      .map((m) => m.label)
      .join(' ');

  return (
    <div className="pt-viz pt-sv">
      <div className="pt-viz-head">
        <p className="pt-viz-problem">{scenario.problem}</p>
        <p className="pt-viz-statement">{scenario.statement}</p>
      </div>

      <div className="pt-viz-body">
        <div className="pt-viz-left">
          <div className="pt-cells" role="list" aria-label="陣列">
            {(step.cells ?? scenario.cells).map((value, i) => {
              const c = step.cls[String(i)];
              return (
                <div className="pt-cell-wrap" key={i} role="listitem">
                  <span className="pt-ptr" aria-hidden="true">
                    {marksAt(i, 'top')}
                  </span>
                  <div className={`pt-cell${c ? ` ${CELL_CLASS[c]}` : ''}`}>{value}</div>
                  <span className="pt-ptr" aria-hidden="true">
                    {marksAt(i, 'bottom')}
                  </span>
                  <span className="pt-idx" aria-hidden="true">
                    {i}
                  </span>
                </div>
              );
            })}
          </div>
          {step.row2 && (
            <div className="pt-row2">
              <p className="pt-row2-label">{scenario.row2Label}</p>
              <div className="pt-cells" role="list" aria-label={scenario.row2Label}>
                {step.row2.map((v, i) => (
                  <div className="pt-cell-wrap" key={i} role="listitem">
                    <div className={`pt-cell${v === '' ? ' pt-cell-empty' : ' in-window'}`}>{v}</div>
                    <span className="pt-idx" aria-hidden="true">
                      {i}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
          <p className="pt-legend">{scenario.legend}</p>

          <div className="pt-status">
            <div>
              <span className={`pt-chip tone-${phase?.tone ?? 'gray'}`}>{phase?.label ?? step.phase}</span>
            </div>
            <p className="pt-note" aria-live="polite">
              {step.note}
            </p>
            {step.aux && <p className="pt-aux">{step.aux}</p>}
            <div className="pt-state-row">
              <span>{step.state}</span>
              <strong>{step.answer}</strong>
            </div>
          </div>
        </div>

        <div className="pt-viz-right">
          <p className="pt-code-cap">Python：亮起來的行就是這一步正在執行的程式</p>
          <pre className="pt-code" aria-label="演算法程式碼">
            <code>
              {code.map((line, n) => (
                <span
                  key={n}
                  className={`pt-line${line.phase && line.phase === step.phase ? ' is-active' : ''}`}
                >
                  {line.text || ' '}
                </span>
              ))}
            </code>
          </pre>
        </div>
      </div>

      <div className="pt-controls">
        <button type="button" className="pt-btn" onClick={() => go(0)} disabled={index === 0}>
          重來
        </button>
        <button type="button" className="pt-btn" onClick={() => go(index - 1)} disabled={index === 0}>
          上一步
        </button>
        <button type="button" className="pt-btn primary" onClick={() => go(index + 1)} disabled={index >= last}>
          下一步
        </button>
        <button type="button" className="pt-btn" onClick={togglePlay}>
          {playing ? '暫停' : index >= last ? '重新播放' : '自動播放'}
        </button>
        <input
          className="pt-range"
          type="range"
          min={0}
          max={last}
          value={index}
          aria-label="演示步驟"
          onChange={(e) => go(Number(e.target.value))}
        />
        <span className="pt-count">
          {index + 1} / {scenario.steps.length}
        </span>
      </div>
    </div>
  );
}
