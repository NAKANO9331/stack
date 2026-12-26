import type { Metadata } from 'next';
import '@/components/patterns/patterns.css';
import { allPatterns, recognizer } from '@/data/patterns';
import PatternRecognizer from '@/components/patterns/PatternRecognizer';

export const metadata: Metadata = {
  title: '題型辨識器',
  description: '回答幾個關於題目條件的問題，找到該看哪一課；條件不符時，也會告訴你為什麼這個技巧不適用。',
};

export default function RecognizerPage() {
  const titles = Object.fromEntries(allPatterns.map((p) => [p.id, p.title]));
  return (
    <div className="pt-page">
      <div className="pt-layout">
        <header>
          <p className="pt-kicker">學習・工具</p>
          <h1 className="pt-title">這題該用哪個技巧？</h1>
          <p className="pt-lede">回答幾個關於題目條件的問題，找到該看哪一課；條件不符時，也會告訴你為什麼這個技巧不適用。</p>
        </header>
        <section className="pt-section" id="recognizer" aria-label="題型辨識器">
          <div className="pt-section-body">
            <PatternRecognizer data={recognizer} patternTitles={titles} />
          </div>
        </section>
      </div>
    </div>
  );
}
