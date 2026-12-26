"use client";

import React, { useMemo } from 'react';
import { Box, ButtonBase } from '@mui/material';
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
    <Box
      role="radiogroup"
      aria-label="選擇要檢視的分類"
      sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mt: 2.5 }}
    >
      {stats.map((s) => {
        const active = s.id === selected;
        return (
          <ButtonBase
            key={s.id ?? 'all'}
            role="radio"
            aria-checked={active}
            title={s.name}
            disabled={s.total === 0}
            onClick={() => onSelect(s.id)}
            sx={{
              gap: 1,
              px: 1.75,
              py: 0.75,
              borderRadius: 980,
              fontSize: '0.85rem',
              bgcolor: active ? 'text.primary' : 'var(--bg-subtle)',
              color: active ? 'background.paper' : 'text.primary',
              '&:hover': { bgcolor: active ? 'text.primary' : 'var(--line)' },
            }}
          >
            {s.label}
            <Box component="span" sx={{ ...numeric, opacity: 0.65 }}>{s.completed}/{s.total}</Box>
          </ButtonBase>
        );
      })}
    </Box>
  );
}
