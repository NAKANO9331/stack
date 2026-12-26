'use client';

import { useEffect, useMemo, useState } from 'react';
import { buildSteps, scenarios, type SearchPhase } from '@/lib/patterns/searchSteps';
import type { CodeLine } from '@/lib/patterns/templateMarkers';

const PHASE_LABEL: Record<SearchPhase, string> = {
  loop: '看範圍',
  mid: '取中間',
  check: '問判斷',
  right: '成立・縮右端',
  left: '不成立・縮左端',
  done: '完成',
};

const STEP_DELAY_MS = 1300;

/**
 * 二分搜尋的逐步演示：紅色是「已確定不成立」、藍色是「已確定成立」，白色是還沒確定的範圍。
 * 步驟由 lib/patterns/searchSteps 事先算好（已用暴力解驗證過），這裡只負責播放。
 */
export default function SearchViz({ scenario: id, code }: { scenario: string; code: CodeLine[] }) {
  const scenario = scenarios[id];
  const steps = useMemo(() => (scenario ? buildSteps(scenario) : []), [scenario]);
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);

  const last = steps.length - 1;

  useEffect(() => {
    if (!playing) return;
    if (index >= last) {
      setPlaying(false);
      return;
    }
    const timer = setTimeout(() => setIndex((i) => Math.min(i + 1, last)), STEP_DELAY_MS);
    return () => clearTimeout(timer);
  }, [playing, index, last]);

  if (!scenario || steps.length === 0) return null;
  const step = steps[index];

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

  // 多一格哨兵：hi 可以等於「最後一格的右邊」，代表全都不成立
  const cellCount = scenario.cells.length + 1;

  return (
    <div className="pt-viz pt-sv">
      <div className="pt-viz-head">
        <p className="pt-viz-problem">{scenario.problem}</p>
        <p className="pt-viz-statement">{scenario.statement}</p>
      </div>

      <div className="pt-viz-body">
        <div className="pt-viz-left">
          <div className="pt-cells" role="list" aria-label={`候選的${scenario.cellLabel}`}>
            {Array.from({ length: cellCount }, (_, i) => {
              const value = scenario.base + i;
              const sentinel = i === cellCount - 1;
              const state = value < step.lo ? 'no' : value >= step.hi ? 'yes' : 'unknown';
              const isMid = step.mid === value;
              const marks = [
                value === step.lo ? 'lo' : '',
                value === step.hi ? 'hi' : '',
              ].filter(Boolean);
              return (
                <div className="pt-cell-wrap" key={i} role="listitem">
                  <span className="pt-ptr" aria-hidden="true">
                    {isMid ? 'mid' : ''}
                  </span>
                  <div
                    className={`pt-cell pt-sv-${state}${isMid ? ' is-mid' : ''}${sentinel ? ' is-sentinel' : ''}`}
                    aria-label={`${scenario.cellLabel} ${value}${sentinel ? '（哨兵：全都不成立時的位置）' : ''}，${
                      state === 'no' ? '已確定不成立' : state === 'yes' ? '已確定成立' : '還沒確定'
                    }${isMid ? '，是 mid' : ''}`}
                  >
                    {sentinel ? '∅' : scenario.cells[i]}
                  </div>
                  <span className="pt-ptr" aria-hidden="true">
                    {marks.join(' ')}
                  </span>
                  <span className="pt-idx" aria-hidden="true">
                    {value}
                  </span>
                </div>
              );
            })}
          </div>
          <p className="pt-legend">
            格子上的數字是題目的資料，底下的小字是候選{scenario.cellLabel}。紅色已確定不成立，藍色已確定成立（∅ 是哨兵：全都不成立時答案停在這裡），白色是還沒確定的範圍。
          </p>

          <div className="pt-status">
            <div>
              <span className={`pt-chip sv-${step.phase}`}>{PHASE_LABEL[step.phase]}</span>
            </div>
            <p className="pt-note" aria-live="polite">
              {step.note}
            </p>
            <div className="pt-state-row">
              <span>{step.state}</span>
              <strong>{step.phase === 'done' ? scenario.answer(step.value ?? step.lo) : `lo = ${step.lo}，hi = ${step.hi}`}</strong>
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
          {index + 1} / {steps.length}
        </span>
      </div>
    </div>
  );
}
