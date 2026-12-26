"use client";

import React, { useEffect, useMemo, useState } from 'react';
import { Box, Button, Checkbox, Divider, LinearProgress, ListItemText, Menu, MenuItem, ToggleButton, ToggleButtonGroup, Typography } from '@mui/material';
import { ExpandMore } from '@mui/icons-material';
import { type Topic } from '../data/topics';
import type { Chapter, Problem } from '../types';
import ChapterView from './ChapterView';
import { topicStats } from '../lib/progress';
import { numeric } from '../theme';
import { PROBLEM_LISTS, matchesListFilter, type ProblemListId } from '@/lib/problemLists';
import { PROBLEM_LEVELS, problemLevel, type ProblemLevel } from '@/lib/problemCategories';
import { onProblemFocus, takePendingProblemFocus } from '@/lib/problemFocus';

interface Filters {
  level: ProblemLevel | null;
  lists: ReadonlySet<ProblemListId>;
  hideCompleted: boolean;
  hidePremium: boolean;
}
const NO_FILTERS: Filters = { level: null, lists: new Set(), hideCompleted: false, hidePremium: false };

const matches = (p: Problem, f: Filters) =>
  !(f.hidePremium && p.isPremium) &&
  !(f.hideCompleted && p.completed) &&
  (f.level === null || problemLevel(p.number) === f.level) &&
  matchesListFilter(p.number, f.lists);

function toggled<T>(set: ReadonlySet<T>, item: T): ReadonlySet<T> {
  const next = new Set(set);
  if (!next.delete(item)) next.add(item);
  return next;
}

export default function TopicTabStructured({ topic, chapters }: { topic: Topic; chapters: Chapter[] }) {
  const [filters, setFilters] = useState<Filters>(NO_FILTERS);
  const [anchor, setAnchor] = useState<HTMLElement | null>(null);
  const change = (next: Partial<Filters>) => setFilters((f) => ({ ...f, ...next }));

  // 搜尋框要求捲動到某一題：清掉會把它藏起來的篩選，捲過去並短暫標示
  const [focusId, setFocusId] = useState<string | null>(null);
  useEffect(() => {
    const id = takePendingProblemFocus();
    if (id) setFocusId(id);
    return onProblemFocus(setFocusId);
  }, []);
  useEffect(() => {
    if (!focusId) return;
    const here = chapters.some((ch) => ch.subsections.some((s) => s.problems.some((p) => p.id === focusId)));
    if (!here) return;
    setFilters(NO_FILTERS);
    const timer = window.setTimeout(() => {
      const el = document.getElementById(`problem-${focusId}`);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
        el.classList.remove('problem-focus');
        void el.offsetWidth; // 重新觸發動畫
        el.classList.add('problem-focus');
      }
      setFocusId(null);
      takePendingProblemFocus();
    }, 150);
    return () => window.clearTimeout(timer);
  }, [focusId, chapters]);

  const visible = useMemo(
    () =>
      chapters
        .map((chapter) => ({
          stats: topicStats({ topicId: topic.id, chapters: [chapter], problems: [] }),
          chapter: {
            ...chapter,
            subsections: chapter.subsections
              .map((s) => {
                // 同一小節裡重複的題目只列一次
                const seen = new Set<string>();
                return { ...s, problems: s.problems.filter((p) => matches(p, filters) && !seen.has(p.id) && !!seen.add(p.id)) };
              })
              .filter((s) => s.problems.length > 0),
          },
        }))
        .filter(({ chapter }) => chapter.subsections.length > 0),
    [topic.id, chapters, filters]
  );

  const { completed, total, percentage } = useMemo(
    () => topicStats({ topicId: topic.id, chapters, problems: [] }),
    [topic.id, chapters]
  );
  const active = filters.lists.size + Number(filters.hideCompleted) + Number(filters.hidePremium);

  return (
    <Box sx={{ px: { xs: 2, md: 4 }, py: { xs: 3, md: 5 }, maxWidth: 880, mx: 'auto' }}>
      <Box component="header" sx={{ mb: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 2, mb: 1.5 }}>
          <Typography variant="h4" component="h1" sx={{ fontSize: { xs: '1.6rem', md: '2rem' } }}>{topic.name}</Typography>
          <Typography sx={{ ml: 'auto', ...numeric, color: 'text.secondary', whiteSpace: 'nowrap' }}>{completed} / {total}</Typography>
        </Box>
        <LinearProgress variant="determinate" value={percentage} aria-label={`已完成 ${completed} / ${total} 題`} sx={{ height: 4 }} />
      </Box>

      <Box sx={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 1, mb: 4 }}>
        <ToggleButtonGroup
          exclusive
          size="small"
          value={filters.level ?? 'all'}
          onChange={(_e, v: ProblemLevel | 'all' | null) => v && change({ level: v === 'all' ? null : v })}
          aria-label="依難度篩選"
        >
          <ToggleButton value="all" sx={{ px: 2 }}>全部</ToggleButton>
          {PROBLEM_LEVELS.map((l) => <ToggleButton key={l.id} value={l.id} sx={{ px: 2 }}>{l.label}</ToggleButton>)}
        </ToggleButtonGroup>
        <Button size="small" endIcon={<ExpandMore />} aria-haspopup="menu" onClick={(e) => setAnchor(e.currentTarget)} sx={{ color: active ? 'primary.main' : 'text.secondary' }}>
          篩選{active > 0 && ` ${active}`}
        </Button>
        <Menu anchorEl={anchor} open={!!anchor} onClose={() => setAnchor(null)} slotProps={{ list: { dense: true, 'aria-label': '篩選' } }}>
          {[
            ...PROBLEM_LISTS.map((l) => ({
              label: l.name, on: filters.lists.has(l.id), toggle: () => change({ lists: toggled(filters.lists, l.id) }),
            })),
            null,
            { label: '隱藏已完成', on: filters.hideCompleted, toggle: () => change({ hideCompleted: !filters.hideCompleted }) },
            { label: '隱藏付費題', on: filters.hidePremium, toggle: () => change({ hidePremium: !filters.hidePremium }) },
          ].map((item, i) =>
            item === null ? <Divider key={i} /> : (
              <MenuItem key={item.label} role="menuitemcheckbox" aria-checked={item.on} onClick={item.toggle}>
                <Checkbox edge="start" size="small" checked={item.on} tabIndex={-1} disableRipple slotProps={{ input: { 'aria-hidden': true } }} sx={{ py: 0.25 }} />
                <ListItemText>{item.label}</ListItemText>
              </MenuItem>
            )
          )}
        </Menu>
        {(active > 0 || filters.level) && (
          <Button size="small" onClick={() => setFilters(NO_FILTERS)} sx={{ color: 'text.secondary' }}>清除</Button>
        )}
      </Box>

      {visible.length === 0 ? (
        <Typography color="text.secondary" sx={{ py: 6, textAlign: 'center' }}>沒有符合條件的題目</Typography>
      ) : (
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
          {visible.map(({ chapter, stats }) => (
            <ChapterView key={chapter.id} chapter={chapter} completed={stats.completed} total={stats.total} />
          ))}
        </Box>
      )}
    </Box>
  );
}
