import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import '@/components/patterns/patterns.css';
import { adjacentLessons, allPatterns, getNode, getPattern, getTopicOf } from '@/data/patterns';
import { topicHref } from '@/data/patterns/nav';
import { loadCodeSamples, loadVizCode, resolveProblems } from '@/lib/patterns/server';
import CodeBlock from '@/components/patterns/CodeBlock';
import CodeTabs, { type CodeTab } from '@/components/patterns/CodeTabs';
import CompareTable from '@/components/patterns/CompareTable';
import DeltaTable from '@/components/patterns/DeltaTable';
import KeyCard from '@/components/patterns/KeyCard';
import LessonToc, { type TocItem } from '@/components/patterns/LessonToc';
import PatternProblemList from '@/components/patterns/PatternProblemList';
import PatternViz from '@/components/patterns/PatternViz';

/** 課程頁分三個區：先理解、再實作、最後練習；本課目錄與頁面上的分區標題用同一份名稱 */
const ZONES = {
  understand: { no: 1, label: '理解', hint: '這個技巧在解決什麼' },
  build: { no: 2, label: '實作', hint: '怎麼寫、換題怎麼改' },
  practice: { no: 3, label: '練習', hint: '做題與避開陷阱' },
} as const;

function Zone({ id, zone }: { id: string; zone: keyof typeof ZONES }) {
  const z = ZONES[zone];
  return (
    <p className="pt-zone" id={id}>
      <span className="pt-zone-no">{z.no}</span>
      {z.label}
      <em>{z.hint}</em>
    </p>
  );
}

interface PageProps {
  params: Promise<{ id: string }>;
}

// 課程內容都是靜態資料，建置時全部產生；未知的 id 直接 404
export const dynamicParams = false;

export function generateStaticParams() {
  return allPatterns.map((p) => ({ id: p.id }));
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { id } = await params;
  const pattern = getPattern(id);
  return pattern ? { title: pattern.title, description: pattern.oneLiner } : { title: '技巧課程' };
}

export default async function PatternLessonPage({ params }: PageProps) {
  const { id } = await params;
  const pattern = getPattern(id);
  const topic = getTopicOf(id);
  if (!pattern || !topic) notFound();

  const problems = resolveProblems(pattern);
  const examples = problems.filter((p) => p.role === 'example');
  const vizCode = loadVizCode(pattern);
  const tabs: CodeTab[] = loadCodeSamples(pattern).map((s) => ({
    id: s.id,
    label: s.label,
    python: <CodeBlock code={s.python} lang="python" />,
    cpp: s.cpp ? <CodeBlock code={s.cpp} lang="cpp" /> : null,
  }));

  const position = topic.patterns.findIndex((p) => p.id === id);
  const { prev, next } = adjacentLessons(id);
  const node = getNode(topic.id);
  const prereqs = (node?.after ?? []).map((a) => getNode(a)).filter((n) => !!n);
  // 上一課、下一課跨主題時，標出它屬於哪個主題
  const titleOf = (lessonId: string) => {
    const t = getTopicOf(lessonId);
    const l = getPattern(lessonId);
    return t && t.id !== topic.id ? `${t.title}・${l?.title}` : l?.title;
  };

  const toc: TocItem[] = [
    { id: 'key', label: '一句話關鍵', zone: ZONES.understand.label },
    { id: 'brute', label: '從暴力解到優化', zone: ZONES.understand.label },
    ...(pattern.viz ? [{ id: 'viz', label: '看它怎麼跑', zone: ZONES.understand.label }] : []),
    { id: 'code', label: '程式碼', zone: ZONES.build.label },
    ...(examples.length >= 2 ? [{ id: 'delta', label: '例題差異', zone: ZONES.build.label }] : []),
    { id: 'compare', label: '跟其他寫法的差別', zone: ZONES.build.label },
    { id: 'problems', label: '題單', zone: ZONES.practice.label },
    { id: 'pitfalls', label: '常見陷阱', zone: ZONES.practice.label },
  ];

  return (
    <div className="pt-page">
      <div className="pt-lesson">
        <LessonToc items={toc} />
        <div className="pt-layout">
        <header>
          <nav className="pt-crumbs" aria-label="所在位置">
            <Link href="/patterns">學習</Link>
            <Link href={topicHref(topic.id)}>{topic.title}</Link>
            <span>
              第 {position + 1} 課 / 共 {topic.patterns.length} 課
            </span>
          </nav>
          <h1 className="pt-title">{pattern.title}</h1>
        </header>

        {position === 0 && prereqs.length > 0 && (
          <p className="pt-prereq">
            建議先學：
            {prereqs.map((n, i) => (
              <span key={n!.id}>
                {i > 0 && '、'}
                <Link href={n!.topic ? topicHref(n!.topic) : n!.fallback?.href ?? '/patterns'}>
                  {n!.title}
                </Link>
              </span>
            ))}
            。{node?.why}
          </p>
        )}

        <Zone id="zone-understand" zone="understand" />
        <div id="key" className="pt-anchor">
          <KeyCard pattern={pattern} />
        </div>

        <section className="pt-section" id="brute" aria-labelledby="brute-title">
          <h2 id="brute-title">從暴力解到優化</h2>
          <p className="pt-sub">先看暴力解哪裡在浪費；優化，就是把浪費的地方拿掉。</p>
          <div className="pt-section-body pt-steps">
            <div className="pt-step">
              <h3>暴力解</h3>
              <p>{pattern.brute.idea}</p>
              <p className="pt-cost">{pattern.brute.cost}</p>
            </div>
            <div className="pt-step">
              <h3>浪費在哪</h3>
              <p>{pattern.brute.waste}</p>
            </div>
            <div className="pt-step is-good">
              <h3>優化</h3>
              <p>{pattern.optimized.idea}</p>
              <p className="pt-cost">{pattern.optimized.cost}</p>
            </div>
          </div>
        </section>

        {pattern.viz && (
          <section className="pt-section" id="viz" aria-labelledby="viz-title">
            <h2 id="viz-title">看它怎麼跑</h2>
            <p className="pt-sub">{topic.copy.vizHint}</p>
            <div className="pt-section-body">
              <PatternViz kind={topic.viz} scenario={pattern.viz} code={vizCode} />
            </div>
          </section>
        )}

        <Zone id="zone-build" zone="build" />
        <section className="pt-section" id="code" aria-labelledby="code-title">
          <h2 id="code-title">程式碼</h2>
          <p className="pt-sub">{topic.copy.code}</p>
          <div className="pt-section-body">
            <CodeTabs tabs={tabs} />
          </div>
        </section>

        {examples.length >= 2 && (
          <section className="pt-section" id="delta" aria-labelledby="delta-title">
            <h2 id="delta-title">例題差異：每題只改了哪裡</h2>
            <p className="pt-sub">{topic.copy.delta}</p>
            <div className="pt-section-body">
              <DeltaTable rows={examples} columns={topic.deltaColumns} />
            </div>
          </section>
        )}

        {pattern.exactly && (
          <section className="pt-section" id="exactly" aria-labelledby="exactly-title">
            <div className="pt-callout">
              <h3 id="exactly-title">{pattern.exactly.title}</h3>
              <p>{pattern.exactly.body}</p>
            </div>
          </section>
        )}

        <section className="pt-section" id="compare" aria-labelledby="compare-title">
          <h2 id="compare-title">跟其他寫法的差別</h2>
          <p className="pt-sub">{topic.copy.compare}</p>
          <div className="pt-section-body">
            <CompareTable topic={topic} currentId={pattern.id} />
          </div>
        </section>

        <Zone id="zone-practice" zone="practice" />
        <section className="pt-section" id="problems" aria-labelledby="problems-title">
          <h2 id="problems-title">題單</h2>
          <p className="pt-sub">題目在 LeetCode 上做；每題旁邊的一句話，是這題的關鍵。</p>
          <div className="pt-section-body">
            <PatternProblemList problems={problems} />
          </div>
        </section>

        <section className="pt-section" id="pitfalls" aria-labelledby="pitfalls-title">
          <h2 id="pitfalls-title">常見陷阱</h2>
          <div className="pt-section-body pt-pits">
            {pattern.pitfalls.map((p) => (
              <div className="pt-pit" key={p.wrong}>
                <p className="wrong">{p.wrong}</p>
                <p className="right">{p.right}</p>
                <p className="why">{p.why}</p>
              </div>
            ))}
          </div>
        </section>

        {pattern.article && (
          <p className="pt-links">
            想看更完整的說明與更多例題：<Link href={pattern.article.href}>{pattern.article.label}</Link>
          </p>
        )}

        <nav className="pt-nav" aria-label="上一課與下一課">
          {prev ? (
            <Link className="pt-card" href={`/patterns/${prev.id}`}>
              <span className="pt-nav-label">上一課</span>
              <h3>{titleOf(prev.id)}</h3>
            </Link>
          ) : (
            <span />
          )}
          {next && (
            <Link className="pt-card next" href={`/patterns/${next.id}`}>
              <span className="pt-nav-label">下一課</span>
              <h3>{titleOf(next.id)}</h3>
            </Link>
          )}
        </nav>
        </div>
      </div>
    </div>
  );
}
