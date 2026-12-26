"use client";

import { useMemo, useState } from 'react';
import { Box, ButtonBase, LinearProgress, Typography } from '@mui/material';
import { type Topic } from '../data/topics';
import type { TopicProgress } from '../types';
import { allProblems } from '../lib/progress';
import CategoryProgress from './CategoryProgress';
import { PROBLEM_CATEGORIES, inCategory, type ProblemCategory } from '@/lib/problemCategories';
import { useLayout } from '@/contexts/LayoutContext';
import { numeric } from '../theme';

/** 總覽：總完成數、難度與題單、各主題。同一題出現在多處只算一次 */
export default function Dashboard({ topics, topicProgress }: { topics: Topic[]; topicProgress: TopicProgress[] }) {
  const { setActiveTab } = useLayout();
  // 目前檢視的分類（難度或題單）；null 表示全部
  const [category, setCategory] = useState<ProblemCategory | null>(null);

  const { overall, rows } = useMemo(() => {
    const count = (list: TopicProgress[]) => {
      const done = new Map<string, boolean>();
      for (const tp of list)
        for (const p of allProblems(tp)) if (category === null || inCategory(p.number, category)) done.set(p.id, p.completed);
      const completed = [...done.values()].filter(Boolean).length;
      return { completed, total: done.size, percentage: done.size ? (completed / done.size) * 100 : 0 };
    };
    return {
      overall: count(topicProgress),
      rows: topics.map((topic) => ({ topic, ...count(topicProgress.filter((t) => t.topicId === topic.id)) })).filter((r) => r.total > 0),
    };
  }, [topics, topicProgress, category]);

  return (
    <Box sx={{ maxWidth: 880, mx: 'auto', px: { xs: 2, md: 4 }, py: { xs: 3, md: 5 } }}>
      <Typography component="h1" sx={{ fontSize: '0.95rem', fontWeight: 600, color: 'text.secondary' }}>
        {PROBLEM_CATEGORIES.find((c) => c.id === category)?.name ?? '全部題目'}
      </Typography>
      <Typography sx={{ ...numeric, fontSize: '2.75rem', fontWeight: 700, lineHeight: 1.2, letterSpacing: '-0.02em' }}>
        {overall.completed}
        <Box component="span" sx={{ fontSize: '1.1rem', fontWeight: 500, color: 'text.secondary', ml: 1, letterSpacing: 0 }}>/ {overall.total} 題</Box>
      </Typography>

      <CategoryProgress topicProgress={topicProgress} selected={category} onSelect={setCategory} />

      <Typography component="h2" sx={{ fontSize: '0.9rem', fontWeight: 600, color: 'text.secondary', mt: 5, mb: 1 }}>主題</Typography>
      {rows.map(({ topic, completed, total, percentage }) => (
        <ButtonBase
          key={topic.id}
          onClick={() => setActiveTab(topic.id)}
          sx={{
            display: 'grid', gridTemplateColumns: { xs: 'minmax(0, 1fr) auto', sm: 'minmax(0, 1fr) 200px 80px' }, gap: 2, alignItems: 'center',
            width: '100%', py: 1.25, px: 1, mx: -1, borderRadius: 2, textAlign: 'left', '&:hover': { bgcolor: 'action.hover' },
          }}
        >
          <Typography noWrap sx={{ fontSize: '0.95rem' }}>{topic.name}</Typography>
          <LinearProgress aria-hidden variant="determinate" value={percentage} sx={{ height: 4, display: { xs: 'none', sm: 'block' } }} />
          <Typography sx={{ ...numeric, fontSize: '0.85rem', color: 'text.secondary', textAlign: 'right' }}>{completed} / {total}</Typography>
        </ButtonBase>
      ))}
    </Box>
  );
}
