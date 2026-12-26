"use client";

import React from 'react';
import { Box, Typography, Checkbox, Link, Tooltip } from '@mui/material';
import {
  CheckCircle as CheckCircleIcon,
  RadioButtonUnchecked as RadioButtonUncheckedIcon,
  WorkspacePremium as PremiumIcon,
  NorthEast as OpenIcon,
} from '@mui/icons-material';
import { Chapter, Problem } from '../types';
import { numeric } from '../theme';
import ProblemListTags from './ProblemListTags';
import { matchesListFilter, type ProblemListId } from '@/lib/problemLists';
import { levelMeta, matchesLevelFilter, problemLevel, type ProblemLevel } from '@/lib/problemCategories';

interface ChapterViewProps {
  chapter: Chapter;
  onToggleProblem: (problemId: string) => void;
  hidePremium?: boolean;
  hideCompleted?: boolean;
  /** 只顯示屬於這些題單的題目；空集合表示不篩選 */
  listFilter?: ReadonlySet<ProblemListId>;
  /** 只顯示這些難度的題目；空集合表示不篩選 */
  levelFilter?: ReadonlySet<ProblemLevel>;
}

// 題庫的難度是 LeetCode 競賽分數（例如 1263），依分數區間上色
const ratingTone = (rating?: number) => {
  if (typeof rating !== 'number' || Number.isNaN(rating)) return null;
  if (rating < 1600) return { color: 'success.main', bg: 'rgba(36, 138, 61, 0.1)' };
  if (rating < 2000) return { color: 'warning.main', bg: 'rgba(178, 80, 0, 0.1)' };
  return { color: 'error.main', bg: 'rgba(215, 0, 21, 0.08)' };
};

const ProblemCard: React.FC<{ problem: Problem; onToggle: (id: string) => void }> = ({ problem, onToggle }) => {
  const tone = ratingTone(problem.difficulty);
  const level = levelMeta(problemLevel(problem.number));
  const done = problem.completed;

  return (
    <Box
      id={`problem-${problem.id}`}
      sx={{
        display: 'flex',
        alignItems: 'flex-start',
        gap: 1,
        p: 1.25,
        pr: 1.75,
        borderRadius: '14px',
        border: '1px solid',
        borderColor: done ? 'rgba(36, 138, 61, 0.25)' : 'divider',
        bgcolor: done ? '#f3faf5' : 'background.paper',
        transition: 'border-color .15s, background-color .15s',
        '&:hover': {
          borderColor: done ? 'rgba(36, 138, 61, 0.45)' : 'var(--line-strong)',
          boxShadow: '0 4px 16px rgba(0, 0, 0, 0.06)',
        },
      }}
    >
      <Checkbox
        checked={done}
        onChange={() => onToggle(problem.id)}
        icon={<RadioButtonUncheckedIcon />}
        checkedIcon={<CheckCircleIcon />}
        slotProps={{ input: { 'aria-label': `${problem.title}：${done ? '標記為未完成' : '標記為已完成'}` } }}
        sx={{
          p: 0.75,
          color: 'text.secondary',
          '&.Mui-checked': { color: 'success.main' },
          '&:hover': { color: done ? 'success.light' : 'primary.main' },
        }}
      />

      <Box sx={{ flexGrow: 1, minWidth: 0, pt: 0.5 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5, minHeight: 20 }}>
          <Typography
            component="span"
            sx={{ ...numeric, fontSize: '0.75rem', color: 'text.secondary' }}
          >
            #{problem.number}
          </Typography>
          {level && (
            <Box
              component="span"
              title={`LeetCode 難度：${level.label}`}
              sx={{ fontSize: '0.7rem', fontWeight: 600, color: level.color }}
            >
              {level.label}
            </Box>
          )}
          {tone && (
            <Box
              component="span"
              title="LeetCode 競賽難度分數"
              sx={{
                ...numeric,
                fontSize: '0.7rem',
                fontWeight: 600,
                px: 0.75,
                py: '1px',
                borderRadius: 1,
                color: tone.color,
                bgcolor: tone.bg,
              }}
            >
              {problem.difficulty}
            </Box>
          )}
          {problem.isPremium && (
            <Tooltip title="LeetCode Premium 題目" arrow>
              <PremiumIcon sx={{ fontSize: 16, color: 'primary.main' }} />
            </Tooltip>
          )}
          {done && problem.completedAt && (
            <Typography
              component="span"
              sx={{ ml: 'auto', ...numeric, fontSize: '0.7rem', color: 'success.main' }}
            >
              {new Date(problem.completedAt).toLocaleDateString('zh-TW', { month: '2-digit', day: '2-digit' })}
            </Typography>
          )}
        </Box>

        <Link
          href={problem.url}
          target="_blank"
          rel="noopener noreferrer"
          underline="none"
          sx={{
            display: '-webkit-box',
            WebkitLineClamp: 2,
            WebkitBoxOrient: 'vertical',
            overflow: 'hidden',
            fontSize: '0.92rem',
            fontWeight: 500,
            lineHeight: 1.45,
            color: done ? 'text.secondary' : 'text.primary',
            '&:hover': { color: 'primary.main' },
            '&:hover .open-icon': { opacity: 1 },
          }}
        >
          {problem.title}
          <OpenIcon
            className="open-icon"
            sx={{ fontSize: 13, ml: 0.5, verticalAlign: 'middle', opacity: 0, transition: 'opacity .15s' }}
          />
        </Link>
        <ProblemListTags number={problem.number} className="plist-tags-card" />
      </Box>
    </Box>
  );
};

const ChapterView: React.FC<ChapterViewProps> = ({
  chapter,
  onToggleProblem,
  hidePremium = false,
  hideCompleted = false,
  listFilter,
  levelFilter,
}) => {
  const all = chapter.subsections.flatMap((s) => s.problems);
  const done = new Set(all.filter((p) => p.completed).map((p) => p.id)).size;
  const total = new Set(all.map((p) => p.id)).size;

  const subsections = chapter.subsections
    .map(subsection => ({
      ...subsection,
      filteredProblems: subsection.problems.filter(problem => {
        if (hidePremium && problem.isPremium) return false;
        if (hideCompleted && problem.completed) return false;
        if (listFilter && !matchesListFilter(problem.number, listFilter)) return false;
        if (levelFilter && !matchesLevelFilter(problem.number, levelFilter)) return false;
        return true;
      })
    }))
    .filter(subsection => subsection.filteredProblems.length > 0);

  if (subsections.length === 0) return null;

  return (
    <Box component="section" id={`chapter-${chapter.id}`}>
      {/* Chapter Title */}
      <Box
        sx={{
          display: 'flex',
          alignItems: 'baseline',
          gap: 2,
          pb: 1.5,
          mb: 3,
          borderBottom: '1px solid',
          borderColor: 'divider',
        }}
      >
        <Typography variant="h5" component="h2" sx={{ fontSize: { xs: '1.2rem', md: '1.4rem' } }}>
          {chapter.title}
        </Typography>
        <Typography sx={{ ml: 'auto', ...numeric, fontSize: '0.8rem', color: 'text.secondary', whiteSpace: 'nowrap' }}>
          <Box component="span" sx={{ color: done === total ? 'success.main' : 'primary.main' }}>{done}</Box>
          {' / '}{total}
        </Typography>
      </Box>

      {/* Subsections */}
      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
        {subsections.map((subsection, index) => (
          <Box key={`${subsection.id}-${index}`} id={`subsection-${chapter.id}-${subsection.id}`}>
            <Typography
              component="h3"
              sx={{ fontSize: '0.9rem', fontWeight: 600, color: 'text.secondary', mb: 1.5 }}
            >
              {subsection.title}
            </Typography>

            <Box
              sx={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(min(100%, 290px), 1fr))',
                gap: 1.25,
              }}
            >
              {subsection.filteredProblems.map((problem, problemIndex) => (
                <ProblemCard
                  key={`${problem.id}-${problemIndex}`}
                  problem={problem}
                  onToggle={onToggleProblem}
                />
              ))}
            </Box>
          </Box>
        ))}
      </Box>
    </Box>
  );
};

export default React.memo(ChapterView);
