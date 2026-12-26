'use client';

import { useEffect, useMemo, useState } from 'react';
import { buildSteps, scenarios, type Phase, type VizMode } from '@/lib/patterns/windowSteps';
import type { CodeLine } from '@/lib/patterns/templateMarkers';

const PHASE_LABEL: Record<Phase, string> = {
  add: '加入右端',
  check: '檢查',
  update: '更新答案',
  shrink: '縮小左端',
  done: '完成',
};

const STEP_DELAY_MS = 1100;

/**
 * 逐步演示：左邊看視窗怎麼移動，右邊看目前這一步正在執行哪幾行程式碼。
 * 步驟由 lib/patterns/windowSteps 事先算好（已用暴力解驗證過），這裡只負責播放。
 */
export default function WindowViz({ mode, code }: { mode: string; code: CodeLine[] }) {
  const scenario = scenarios[mode as VizMode];
  const steps = useMemo(() => buildSteps(scenario), [scenario]);
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);

  const last = steps.length - 1;
  const step = steps[index];
  const windowSize = Math.max(0, step.right - step.left + 1);

  useEffect(() => {
    if (!playing) return;
    if (index >= last) {
      setPlaying(false);
      return;
    }
    const timer = setTimeout(() => setIndex((i) => Math.min(i + 1, last)), STEP_DELAY_MS);
    return () => clearTimeout(timer);
  }, [playing, index, last]);

  const go = (i: number) => {
    setPlaying(false);
    setIndex(Math.max(0, Math.min(last, i)));
  };

  const togglePlay = () => {
    if (playing) {
      setPlaying(false);
      return;
    }
    // 播到最後再按一次播放，從頭開始
    if (index >= last) setIndex(0);
    setPlaying(true);
  };

  return (
    <div className="pt-viz">
      <div className="pt-viz-head">
        <p className="pt-viz-problem">{scenario.problem}</p>
        <p className="pt-viz-statement">
          {scenario.statement}
          {scenario.k ? `（k = ${scenario.k}）` : ''}
        </p>
      </div>

      <div className="pt-viz-body">
        <div className="pt-viz-left">
          <div className="pt-cells" role="list" aria-label="陣列與視窗">
            {scenario.items.map((value, i) => {
              const inWindow = windowSize > 0 && i >= step.left && i <= step.right;
              const inBest = step.best !== null && i >= step.best[0] && i <= step.best[1];
              return (
                <div className="pt-cell-wrap" key={i} role="listitem">
                  <span className="pt-ptr" aria-hidden="true">
                    {windowSize > 0 && i === step.right ? 'R' : ''}
                  </span>
                  <div
                    className={`pt-cell${inWindow ? ' in-window' : ''}${inBest ? ' is-best' : ''}`}
                    aria-label={`第 ${i} 格，值 ${value}${inWindow ? '，在視窗內' : ''}${inBest ? '，是目前最佳視窗' : ''}`}
                  >
                    {value}
                  </div>
                  <span className="pt-ptr" aria-hidden="true">
                    {i === step.left && step.left < scenario.items.length ? 'L' : ''}
                  </span>
                  <span className="pt-idx" aria-hidden="true">
                    {i}
                  </span>
                </div>
              );
            })}
          </div>
          <p className="pt-legend">
            藍色是目前的視窗，L、R 是左右端；綠色外框是目前找到的最佳視窗。
          </p>

          <div className="pt-status">
            <div>
              <span className={`pt-chip ${step.phase}`}>{PHASE_LABEL[step.phase]}</span>
            </div>
            <p className="pt-note" aria-live="polite">
              {step.note}
            </p>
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
          {index + 1} / {steps.length}
        </span>
      </div>
    </div>
  );
}
