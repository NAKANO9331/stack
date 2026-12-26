"use client";

import React, { useMemo } from 'react';
import { Box, ButtonBase, LinearProgress, Paper, Typography } from '@mui/material';
import { TopicProgress } from '../types';
import { allProblems } from '../lib/progress';
import { PROBLEM_CATEGORIES, inCategory, type ProblemCategory } from '@/lib/problemCategories';
import { numeric } from '../theme';

interface CategoryProgressProps {
  topicProgress: TopicProgress[];
  selected: ProblemCategory | null;
  onSelect: (category: ProblemCategory | null) => void;
}

/**
 * 依難度與題單看進度。同一題可能出現在好幾個主題，這裡以題號去重：
 * 只要在任一個主題打勾就算完成。
 */
export default function CategoryProgress({ topicProgress, selected, onSelect }: CategoryProgressProps) {
  const stats = useMemo(() => {
    const done = new Map<string, boolean>();
    for (const tp of topicProgress)
      for (const p of allProblems(tp)) {
        const key = String(p.number);
        done.set(key, !!p.completed || !!done.get(key));
      }
    const all = { id: null, label: '全部', name: '所有題目', color: '#0071e3', completed: 0, total: 0 };
    for (const d of done.values()) {
      all.total += 1;
      if (d) all.completed += 1;
    }
    const rows = PROBLEM_CATEGORIES.map((c) => {
      let completed = 0;
      let total = 0;
      for (const [number, d] of done) {
        if (!inCategory(number, c.id)) continue;
        total += 1;
        if (d) completed += 1;
      }
      return { ...c, completed, total };
    });
    return [all, ...rows];
  }, [topicProgress]);

  return (
    <Paper elevation={0} sx={{ p: 3, mb: 4, border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
      <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 1.5, mb: 2, flexWrap: 'wrap' }}>
        <Typography variant="h6" sx={{ fontWeight: 600 }}>分類進度</Typography>
        <Typography variant="body2" color="text.secondary">
          點一個分類，下方的統計、主題進度與最近完成都只算這一類
        </Typography>
      </Box>
      <Box
        role="radiogroup"
        aria-label="選擇要檢視的分類"
        sx={{ display: 'grid', gridTemplateColumns: { xs: 'repeat(2, minmax(0, 1fr))', sm: 'repeat(3, minmax(0, 1fr))', md: 'repeat(5, minmax(0, 1fr))' }, gap: 1.5 }}
      >
        {stats.map((s) => {
          const active = s.id === selected;
          const pct = s.total > 0 ? (s.completed / s.total) * 100 : 0;
          return (
            <ButtonBase
              key={s.id ?? 'all'}
              role="radio"
              aria-checked={active}
              title={s.name}
              disabled={s.total === 0}
              onClick={() => onSelect(s.id)}
              sx={{
                display: 'block',
                textAlign: 'left',
                p: 1.5,
                borderRadius: 1.5,
                border: '1px solid',
                borderColor: active ? 'primary.main' : 'divider',
                bgcolor: active ? 'rgba(0, 113, 227, 0.06)' : 'background.paper',
                transition: 'border-color .15s, background-color .15s',
                '&:hover': { borderColor: active ? 'primary.main' : 'var(--line-strong)' },
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75, mb: 1 }}>
                <Box sx={{ width: 8, height: 8, borderRadius: '50%', bgcolor: s.color, flexShrink: 0 }} />
                <Typography sx={{ fontSize: '0.85rem', fontWeight: 600 }} noWrap>{s.label}</Typography>
              </Box>
              <Typography sx={{ ...numeric, fontSize: '1.1rem', fontWeight: 600, lineHeight: 1.2 }}>
                {s.completed}
                <Box component="span" sx={{ color: 'text.secondary', fontSize: '0.8rem', ml: 0.5 }}>/ {s.total}</Box>
              </Typography>
              <LinearProgress
                variant="determinate"
                value={pct}
                aria-label={`${s.label}：已完成 ${s.completed} / ${s.total} 題`}
                sx={{
                  mt: 1,
                  height: 4,
                  borderRadius: 1,
                  backgroundColor: 'var(--bg-subtle)',
                  '& .MuiLinearProgress-bar': { backgroundColor: s.color },
                }}
              />
            </ButtonBase>
          );
        })}
      </Box>
    </Paper>
  );
}
