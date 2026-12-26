import type { Metadata } from 'next';
import Link from 'next/link';
import '@/components/patterns/patterns.css';
import { getNode, getPattern, learningPath, patternTopics } from '@/data/patterns';
import { RECOGNIZER_HREF } from '@/data/patterns/nav';
import { progressKey } from '@/lib/patterns/progress';
import { resolveProblems } from '@/lib/patterns/server';
import PathMap, { type PathStageView } from '@/components/patterns/PathMap';

export const metadata: Metadata = {
  title: '學習路線',
  description: '先學會辨認題型，再學解法：照路線一個主題一個主題學，每一課都有關鍵卡、逐步演示與題單。',
};

/** 學習模組的首頁：只放「路線」。題型辨識器與各主題、各課各有自己的頁面（側邊欄可直接前往）。 */
export default function PatternsPage() {
  const stages: PathStageView[] = learningPath.stages.map((stage) => ({
    id: stage.id,
    title: stage.title,
    summary: stage.summary,
    nodes: stage.nodes.map((node) => {
      const topic = patternTopics.find((t) => t.id === node.topic);
      return {
        id: node.id,
        topic: topic?.id,
        title: node.title,
        why: node.why,
        after: (node.after ?? []).map((a) => getNode(a)?.title ?? a),
        fallback: node.fallback,
        lessons: (topic?.patterns ?? []).map((pattern) => ({
          id: pattern.id,
          title: getPattern(pattern.id)?.title ?? pattern.id,
          oneLiner: pattern.oneLiner,
          keys: resolveProblems(pattern).map((r) => progressKey(r.topicId, r.id)),
        })),
      };
    }),
  }));
  const lessonCount = patternTopics.reduce((n, t) => n + t.patterns.length, 0);

  return (
    <div className="pt-page">
      <div className="pt-layout">
        <header>
          <p className="pt-kicker">學習</p>
          <h1 className="pt-title">先學會辨認，再學解法</h1>
          <p className="pt-lede">
            看完整篇解法卻換一題就不會，通常是因為沒學到「為什麼想得到」。每一課都從題目的條件出發：看到什麼訊號、
            為什麼暴力解在浪費、優化抓住了哪個關鍵，再用逐步演示和例題對照把它固定下來。
          </p>
        </header>

        <div className="pt-entries">
          <Link className="pt-card pt-entry" href={RECOGNIZER_HREF}>
            <h3>這題該用哪個技巧？</h3>
            <p>已經有題目、不知道從哪一課看起？回答幾個關於題目條件的問題，找到對應的課。</p>
            <p className="pt-card-meta">題型辨識器 →</p>
          </Link>
          <Link className="pt-card pt-entry" href="/articles">
            <h3>想先把觀念讀紮實？</h3>
            <p>從複雜度、資料結構到各種演算法，依章節說明原理與實作。課程裡遇到不熟的觀念，也會連到對應的文章。</p>
            <p className="pt-card-meta">文章 →</p>
          </Link>
        </div>

        <section className="pt-section" id="path" aria-labelledby="path-title">
          <h2 id="path-title">學習路線</h2>
          <p className="pt-sub">
            共 {patternTopics.length} 個主題、{lessonCount} 課。照順序學，每個主題都建立在前面的基礎上；規劃中的主題先連到現有文章。
          </p>
          <div className="pt-section-body">
            <PathMap stages={stages} />
          </div>
        </section>
      </div>
    </div>
  );
}
