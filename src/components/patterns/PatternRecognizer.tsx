'use client';

import { useState } from 'react';
import Link from 'next/link';
import type { RecognizerData, RecognizerResult } from '@/data/patterns';

interface Answer {
  nodeId: string;
  optionIndex: number;
}

/**
 * 題型辨識器：用幾個問題，從題目的條件走到該用哪個技巧，
 * 也會告訴你「什麼情況下視窗法不適用」。
 */
export default function PatternRecognizer({
  data,
  patternTitles,
}: {
  data: RecognizerData;
  patternTitles: Record<string, string>;
}) {
  const [answers, setAnswers] = useState<Answer[]>([]);

  const lastOption = answers.length
    ? data.nodes[answers[answers.length - 1].nodeId].options[answers[answers.length - 1].optionIndex]
    : null;
  const result: RecognizerResult | null = lastOption?.result ?? null;
  const currentId = answers.length === 0 ? data.start : lastOption?.next ?? null;
  const node = currentId ? data.nodes[currentId] : null;

  const choose = (optionIndex: number) => {
    if (!currentId) return;
    setAnswers((prev) => [...prev, { nodeId: currentId, optionIndex }]);
  };

  return (
    <div className="pt-rec">
      {answers.length > 0 && (
        <div className="pt-rec-trail" aria-label="你已經回答的問題">
          {answers.map((a, i) => (
            <span className="pt-trail-item" key={i}>
              {data.nodes[a.nodeId].options[a.optionIndex].label}
            </span>
          ))}
        </div>
      )}

      {node && (
        <div>
          <p className="pt-rec-q">{node.question}</p>
          {node.help && <p className="pt-rec-help">{node.help}</p>}
          <div className="pt-rec-opts">
            {node.options.map((o, i) => (
              <button type="button" className="pt-opt" key={o.label} onClick={() => choose(i)}>
                {o.label}
              </button>
            ))}
          </div>
        </div>
      )}

      {result && (
        <div className={`pt-result ${result.kind === 'none' ? 'none' : ''}`} aria-live="polite">
          {result.kind === 'pattern' ? (
            <>
              <h3>用「{patternTitles[result.pattern] ?? result.pattern}」</h3>
              <p>{result.why}</p>
              <Link
                className="pt-linkbtn"
                href={`/patterns/${result.pattern}${result.anchor ? `#${result.anchor}` : ''}`}
              >
                前往這一課
              </Link>
            </>
          ) : (
            <>
              <h3>{result.title}</h3>
              <p>{result.body}</p>
            </>
          )}
        </div>
      )}

      {answers.length > 0 && (
        <div className="pt-rec-actions">
          <button type="button" className="pt-btn" onClick={() => setAnswers((prev) => prev.slice(0, -1))}>
            回上一題
          </button>
          <button type="button" className="pt-btn" onClick={() => setAnswers([])}>
            重新開始
          </button>
        </div>
      )}
    </div>
  );
}
