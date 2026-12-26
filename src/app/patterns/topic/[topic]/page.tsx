import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import '@/components/patterns/patterns.css';
import { getNode, getNodeOfTopic, getStageOfTopic, patternTopics } from '@/data/patterns';
import { topicHref } from '@/data/patterns/nav';
import { progressKey } from '@/lib/patterns/progress';
import { resolveProblems } from '@/lib/patterns/server';
import CompareTable from '@/components/patterns/CompareTable';
import TopicLessonList, { type TopicLessonView } from '@/components/patterns/TopicLessonList';

interface PageProps {
  params: Promise<{ topic: string }>;
}

// 主題頁也是靜態資料；未知的主題直接 404
export const dynamicParams = false;

export function generateStaticParams() {
  return patternTopics.map((t) => ({ topic: t.id }));
}

export async function generateMetadata({ params }: PageProps): Promise<Metadata> {
  const { topic: id } = await params;
  const topic = patternTopics.find((t) => t.id === id);
  return topic ? { title: topic.title, description: topic.summary } : { title: '學習' };
}

/** 一個主題的頁面：主題說明、各技巧怎麼選、課程清單（含進度）、上一個／下一個主題 */
export default async function TopicPage({ params }: PageProps) {
  const { topic: id } = await params;
  const index = patternTopics.findIndex((t) => t.id === id);
  if (index < 0) notFound();
  const topic = patternTopics[index];
  const stage = getStageOfTopic(topic.id);
  const node = getNodeOfTopic(topic.id);
  const prereqs = (node?.after ?? []).map((a) => getNode(a)).filter((n) => !!n);
  const prev = index > 0 ? patternTopics[index - 1] : null;
  const next = index < patternTopics.length - 1 ? patternTopics[index + 1] : null;

  const lessons: TopicLessonView[] = topic.patterns.map((p) => {
    const count = (role: string) => p.problems.filter((x) => x.role === role).length;
    return {
      id: p.id,
      title: p.title,
      oneLiner: p.oneLiner,
      counts: { example: count('example'), practice: count('practice'), challenge: count('challenge') },
      keys: resolveProblems(p).map((r) => progressKey(r.topicId, r.id)),
    };
  });

  return (
    <div className="pt-page">
      <div className="pt-layout">
        <header>
          <nav className="pt-crumbs" aria-label="所在位置">
            <Link href="/patterns">學習</Link>
            {stage && <span>{stage.title}</span>}
          </nav>
          <h1 className="pt-title">{topic.title}</h1>
          <p className="pt-lede">{topic.summary}</p>
        </header>

        {prereqs.length > 0 && (
          <p className="pt-prereq">
            建議先學：
            {prereqs.map((n, i) => (
              <span key={n!.id}>
                {i > 0 && '、'}
                {n!.topic ? <Link href={topicHref(n!.topic)}>{n!.title}</Link> : n!.title}
              </span>
            ))}
            。{node?.why}
          </p>
        )}

        <section className="pt-section" id="lessons" aria-labelledby="lessons-title">
          <h2 id="lessons-title">這個主題的課程</h2>
          <p className="pt-sub">共 {lessons.length} 課，照順序學。</p>
          <div className="pt-section-body">
            <TopicLessonList lessons={lessons} />
          </div>
        </section>

        <section className="pt-section" id="compare" aria-labelledby="compare-title">
          <h2 id="compare-title">這幾種寫法怎麼選</h2>
          <p className="pt-sub">{topic.copy.compare}</p>
          <div className="pt-section-body">
            <CompareTable topic={topic} />
          </div>
        </section>

        <nav className="pt-nav" aria-label="上一個與下一個主題">
          {prev ? (
            <Link className="pt-card" href={topicHref(prev.id)}>
              <span className="pt-nav-label">上一個主題</span>
              <h3>{prev.title}</h3>
            </Link>
          ) : (
            <span />
          )}
          {next && (
            <Link className="pt-card next" href={topicHref(next.id)}>
              <span className="pt-nav-label">下一個主題</span>
              <h3>{next.title}</h3>
            </Link>
          )}
        </nav>
      </div>
    </div>
  );
}
