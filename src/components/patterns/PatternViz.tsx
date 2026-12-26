import type { CodeLine } from '@/lib/patterns/templateMarkers';
import type { VizKind } from '@/data/patterns';
import WindowViz from './WindowViz';
import SearchViz from './SearchViz';
import TraceViz from './TraceViz';

/** 依主題的視覺化種類，挑對應的逐步演示元件 */
export default function PatternViz({ kind, scenario, code }: { kind: VizKind; scenario: string; code: CodeLine[] }) {
  if (kind === 'search') return <SearchViz scenario={scenario} code={code} />;
  if (kind === 'trace') return <TraceViz scenario={scenario} code={code} />;
  return <WindowViz mode={scenario} code={code} />;
}
