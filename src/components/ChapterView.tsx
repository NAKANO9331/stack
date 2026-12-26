"use client";

import React from 'react';
import { Box, Typography } from '@mui/material';
import type { Chapter } from '../types';
import { numeric } from '../theme';
import ProblemRow from '@/features/practice/ProblemRow';

/** 一章的題目；chapter 已經套用篩選，完成數由呼叫端依完整題單計算 */
function ChapterView({ chapter, completed, total }: { chapter: Chapter; completed: number; total: number }) {
  return (
    <Box component="section" id={`chapter-${chapter.id}`}>
      <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 2, mb: 1 }}>
        <Typography component="h2" sx={{ fontSize: '1.2rem', fontWeight: 600 }}>{chapter.title}</Typography>
        <Typography sx={{ ml: 'auto', ...numeric, fontSize: '0.8rem', color: completed === total ? 'success.main' : 'text.secondary', whiteSpace: 'nowrap' }}>
          {completed} / {total}
        </Typography>
      </Box>
      {chapter.subsections.map((subsection) => (
        <Box key={subsection.id} id={`subsection-${chapter.id}-${subsection.id}`} sx={{ mt: 2.5 }}>
          <Typography component="h3" sx={{ fontSize: '0.85rem', fontWeight: 600, color: 'text.secondary', mb: 0.5 }}>
            {subsection.title}
          </Typography>
          <Box component="ul" sx={{ m: 0, p: 0 }}>
            {subsection.problems.map((problem) => <ProblemRow key={problem.id} problem={problem} />)}
          </Box>
        </Box>
      ))}
    </Box>
  );
}

export default React.memo(ChapterView);
