'use client';

import { useMemo, useState, type ReactNode } from 'react';
import { Box, Button, Menu, MenuItem, Typography } from '@mui/material';
import { ExpandMore } from '@mui/icons-material';
import Loading from '@/components/layout/Loading';
import { useLayout } from '@/contexts/LayoutContext';
import { topics } from '@/data/topics';
import { useProblemRecords } from '@/features/journal/useJournal';
import ProblemRow from '@/features/practice/ProblemRow';
import { localDay } from '@/lib/dates';
import { allProblems } from '@/lib/progress';
import type { Problem } from '@/types';
import { planToday } from './today';

const TOPIC_KEY = 'stack-today-topic';

function Section({ title, action, children }: { title: string; action?: ReactNode; children: ReactNode }) {
  return (
    <Box component="section" aria-label={title} sx={{ mt: 5 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', minHeight: 32, mb: 0.5 }}>
        <Typography component="h2" sx={{ fontSize: '0.9rem', fontWeight: 600, color: 'text.secondary' }}>{title}</Typography>
        {action}
      </Box>
      <Box component="ul" sx={{ m: 0, p: 0 }}>{children}</Box>
    </Box>
  );
}

/** 今日：到期的複習，加上接著上次主題的新題 */
export default function TodayView() {
  const { topicProgress, progressReady, currentTopicId } = useLayout();
  const records = useProblemRecords();
  const [extra, setExtra] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  const [anchor, setAnchor] = useState<HTMLElement | null>(null);

  const saved = progressReady ? Number(localStorage.getItem(TOPIC_KEY)) : 0;
  const topicId = picked ?? (topics.some((t) => t.id === saved) ? saved : currentTopicId);
  const today = localDay(new Date());

  const byId = useMemo(() => {
    const map = new Map<string, Problem>();
    for (const tp of topicProgress) for (const p of allProblems(tp)) if (!map.has(p.id)) map.set(p.id, p);
    return map;
  }, [topicProgress]);

  const plan = useMemo(() => {
    // 題庫裡找不到的（例如舊版自訂題目）無法顯示，不排入今日
    const known = new Map([...records].filter(([id]) => byId.has(id)));
    const topic = topicProgress.find((t) => t.topicId === topicId);
    const candidates = topic ? allProblems(topic).filter((p) => !p.isPremium).map((p) => p.id) : [];
    return planToday(known, candidates, today, extra);
  }, [records, byId, topicProgress, topicId, today, extra]);

  if (!progressReady) return <Loading />;

  const rows = (ids: string[], recall = false) => ids.map((id) => <ProblemRow key={id} problem={byId.get(id)!} recall={recall} />);
  const left = plan.reviews.length + plan.fresh.length;
  const topicName = topics.find((t) => t.id === topicId)!.name;
  const choose = (id: number) => {
    localStorage.setItem(TOPIC_KEY, String(id));
    setPicked(id);
    setAnchor(null);
  };

  return (
    <Box sx={{ maxWidth: 760, mx: 'auto', px: { xs: 2, md: 4 }, py: { xs: 4, md: 7 } }}>
      <Typography component="h1" variant="h4">今日</Typography>
      <Typography sx={{ mt: 0.5, color: 'text.secondary' }}>
        {left > 0 ? `還有 ${left} 題` : '今天的份量完成了'}
        {plan.done.length > 0 && `，已完成 ${plan.done.length} 題`}
      </Typography>

      {plan.reviews.length > 0 && <Section title="複習">{rows(plan.reviews, true)}</Section>}

      <Section
        title="新題"
        action={
          <>
            <Button size="small" endIcon={<ExpandMore />} onClick={(e) => setAnchor(e.currentTarget)} aria-haspopup="menu" sx={{ color: 'text.secondary', mr: -1 }}>
              {topicName}
            </Button>
            <Menu anchorEl={anchor} open={!!anchor} onClose={() => setAnchor(null)} slotProps={{ list: { dense: true, 'aria-label': '新題的主題' } }}>
              {topics.map((t) => (
                <MenuItem key={t.id} selected={t.id === topicId} onClick={() => choose(t.id)}>{t.name}</MenuItem>
              ))}
            </Menu>
          </>
        }
      >
        {plan.fresh.length > 0 ? rows(plan.fresh) : (
          <Box component="li" sx={{ listStyle: 'none', py: 1.5, fontSize: '0.9rem', color: 'text.secondary' }}>
            {left === 0 || plan.done.length > 0 ? '今天的新題做完了' : '這個主題都做過了，換一個主題吧'}
          </Box>
        )}
      </Section>

      {left === 0 && (
        <Button onClick={() => setExtra((n) => n + 1)} sx={{ mt: 2, ml: -1 }}>再來幾題</Button>
      )}

      {plan.done.length > 0 && <Section title="今天完成">{rows(plan.done)}</Section>}
    </Box>
  );
}
