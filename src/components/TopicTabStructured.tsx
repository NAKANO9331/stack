"use client";

import React, { useEffect, useMemo, useState } from 'react';
import { Box, Typography, LinearProgress, Chip } from '@mui/material';
import {
  VisibilityOff as VisibilityOffIcon,
  WorkspacePremium as PremiumIcon,
} from '@mui/icons-material';
import { Topic, splitTopicTitle } from '../data/topics';
import { Problem, Chapter } from '../types';
import ChapterView from './ChapterView';
import { topicStats } from '../lib/progress';
import { numeric } from '../theme';
import { PROBLEM_LISTS, matchesListFilter, problemLists, type ProblemListId } from '@/lib/problemLists';
import { PROBLEM_LEVELS, matchesLevelFilter, problemLevel, type ProblemLevel } from '@/lib/problemCategories';
import { onProblemFocus, takePendingProblemFocus } from '@/lib/problemFocus';

/** 在集合中加入或移除一項，回傳新的集合 */
function toggled<T>(set: ReadonlySet<T>, item: T): ReadonlySet<T> {
  const next = new Set(set);
  if (next.has(item)) next.delete(item);
  else next.add(item);
  return next;
}

interface TopicTabStructuredProps {
  topic: Topic;
  chapters: Chapter[];
  onToggleProblem: (problemId: string) => void;
  onAddProblem: (problem: Problem) => void;
  onAddChapter: (chapter: Chapter) => void;
  onAddSubsection: (chapterId: string, subsection: { id: string; title: string; problems: Problem[] }) => void;
}

const TopicTabStructured: React.FC<TopicTabStructuredProps> = ({
  topic,
  chapters,
  onToggleProblem,
}) => {
  const [hidePremium, setHidePremium] = useState(false);
  const [hideCompleted, setHideCompleted] = useState(false);
  const [listFilter, setListFilter] = useState<ReadonlySet<ProblemListId>>(() => new Set());

  const [levelFilter, setLevelFilter] = useState<ReadonlySet<ProblemLevel>>(() => new Set());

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
    setHidePremium(false);
    setHideCompleted(false);
    setListFilter(new Set());
    setLevelFilter(new Set());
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

  // 這個主題裡，每個題單、每個難度各有幾題（同一題出現在多個章節只算一次）
  const counts = useMemo(() => {
    const seen = new Map<string, Set<string>>();
    const add = (key: string, id: string) => {
      if (!seen.has(key)) seen.set(key, new Set());
      seen.get(key)!.add(id);
    };
    for (const chapter of chapters)
      for (const sub of chapter.subsections)
        for (const p of sub.problems) {
          for (const id of problemLists(p.number)) add(id, p.id);
          const level = problemLevel(p.number);
          if (level) add(level, p.id);
        }
    return new Map([...seen].map(([key, set]) => [key, set.size]));
  }, [chapters]);

  // 套用所有篩選後還剩幾題；0 題時顯示提示，而不是一片空白
  const visibleCount = useMemo(() => {
    const ids = new Set<string>();
    for (const chapter of chapters)
      for (const sub of chapter.subsections)
        for (const p of sub.problems) {
          if (hidePremium && p.isPremium) continue;
          if (hideCompleted && p.completed) continue;
          if (!matchesListFilter(p.number, listFilter)) continue;
          if (!matchesLevelFilter(p.number, levelFilter)) continue;
          ids.add(p.id);
        }
    return ids.size;
  }, [chapters, hidePremium, hideCompleted, listFilter, levelFilter]);

  const filterRows = [
    {
      label: '難度',
      items: PROBLEM_LEVELS.map((l) => ({ id: l.id, label: l.label, name: `LeetCode 難度：${l.label}`, color: l.color })),
      selected: levelFilter as ReadonlySet<string>,
      toggle: (id: string) => setLevelFilter((prev) => toggled(prev, id as ProblemLevel)),
      clear: () => setLevelFilter(new Set()),
    },
    {
      label: '題單',
      items: PROBLEM_LISTS.map((l) => ({ id: l.id, label: l.label, name: l.name, color: l.color })),
      selected: listFilter as ReadonlySet<string>,
      toggle: (id: string) => setListFilter((prev) => toggled(prev, id as ProblemListId)),
      clear: () => setListFilter(new Set()),
    },
  ];

  // 同一題出現在多個章節只算一次
  const { completed, total, percentage } = useMemo(
    () => topicStats({ topicId: topic.id, chapters, problems: [] }),
    [topic.id, chapters]
  );
  const { name, tags } = splitTopicTitle(topic.title);

  const filters = [
    { label: '隱藏 Premium', icon: <PremiumIcon />, active: hidePremium, toggle: () => setHidePremium((v) => !v) },
    { label: '隱藏已完成', icon: <VisibilityOffIcon />, active: hideCompleted, toggle: () => setHideCompleted((v) => !v) },
  ];

  return (
    <Box sx={{ px: { xs: 2, md: 4 }, py: { xs: 3, md: 4 }, maxWidth: 1280, mx: 'auto' }}>
      {/* Topic Header */}
      <Box
        component="header"
        sx={{
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', lg: 'minmax(0, 1fr) 320px' },
          gap: 3,
          alignItems: 'end',
          mb: 4,
        }}
      >
        <Box>
          <Typography variant="overline" sx={{ color: 'primary.main', display: 'block', mb: 0.5 }}>
            主題 {String(topic.id).padStart(2, '0')}
          </Typography>
          <Typography variant="h4" component="h1" sx={{ fontSize: { xs: '1.6rem', md: '2.1rem' }, mb: 1.5 }}>
            {name}
          </Typography>
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.75 }}>
            {tags.map((tag) => (
              <Chip
                key={tag}
                label={tag}
                size="small"
                sx={{ color: 'text.secondary', bgcolor: 'var(--bg-subtle)', fontWeight: 500 }}
              />
            ))}
          </Box>
        </Box>

        {/* Progress */}
        <Box
          sx={{
            p: 2.5,
            borderRadius: '18px',
            bgcolor: 'var(--bg-subtle)',
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', mb: 1.5 }}>
            <Typography sx={{ ...numeric, fontSize: '1.75rem', fontWeight: 600, lineHeight: 1 }}>
              {completed}
              <Box component="span" sx={{ color: 'text.secondary', fontSize: '1rem', ml: 0.75 }}>
                / {total}
              </Box>
            </Typography>
            <Typography sx={{ ...numeric, color: 'primary.main', fontWeight: 600 }}>
              {percentage.toFixed(1)}%
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={percentage}
            aria-label={`已完成 ${completed} / ${total} 題`}
          />
        </Box>
      </Box>

      {/* Filter Controls */}
      <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 1.5 }}>
        {filters.map((f) => (
          <Chip
            key={f.label}
            icon={f.icon}
            label={f.label}
            onClick={f.toggle}
            aria-pressed={f.active}
            variant={f.active ? 'filled' : 'outlined'}
            color={f.active ? 'primary' : 'default'}
            sx={{
              height: 32,
              px: 0.5,
              ...(f.active ? {} : { borderColor: 'divider', color: 'text.secondary' }),
              '& .MuiChip-icon': { fontSize: 16 },
            }}
          />
        ))}
      </Box>

      {/* 難度與題單篩選：同一列可多選（符合任一個即可），兩列之間要同時符合 */}
      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1, mb: 4 }}>
        {filterRows.map((row) => (
          <Box
            key={row.label}
            role="group"
            aria-label={`依${row.label}篩選`}
            sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', alignItems: 'center' }}
          >
            <Typography component="span" sx={{ fontSize: '0.8rem', color: 'text.secondary', width: 32, flexShrink: 0 }}>
              {row.label}
            </Typography>
            {row.items.map((item) => {
              const count = counts.get(item.id) ?? 0;
              const active = row.selected.has(item.id);
              return (
                <Chip
                  key={item.id}
                  label={
                    <Box component="span" sx={{ display: 'inline-flex', alignItems: 'center', gap: 0.75 }}>
                      <Box component="span" sx={{ width: 7, height: 7, borderRadius: '50%', bgcolor: item.color }} />
                      {item.label}
                      <Box component="span" sx={{ ...numeric, opacity: 0.7 }}>{count}</Box>
                    </Box>
                  }
                  title={item.name}
                  onClick={() => row.toggle(item.id)}
                  disabled={count === 0 && !active}
                  aria-pressed={active}
                  variant={active ? 'filled' : 'outlined'}
                  color={active ? 'primary' : 'default'}
                  sx={{ height: 32, px: 0.25, ...(active ? {} : { borderColor: 'divider', color: 'text.secondary' }) }}
                />
              );
            })}
            {row.selected.size > 0 && (
              <Chip
                label="清除"
                size="small"
                onClick={row.clear}
                sx={{ height: 28, color: 'text.secondary', bgcolor: 'transparent' }}
              />
            )}
          </Box>
        ))}
      </Box>

      {/* Chapters Container */}
      {chapters.length === 0 ? (
        <Box
          sx={{
            p: 6,
            textAlign: 'center',
            border: '1px dashed',
            borderColor: 'divider',
            borderRadius: '18px',
          }}
        >
          <Typography color="text.secondary">這個主題還沒有題目</Typography>
        </Box>
      ) : visibleCount === 0 ? (
        <Box
          sx={{
            p: 6,
            textAlign: 'center',
            border: '1px dashed',
            borderColor: 'divider',
            borderRadius: '18px',
          }}
        >
          <Typography color="text.secondary">沒有符合篩選條件的題目</Typography>
        </Box>
      ) : (
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
          {chapters.map(chapter => (
            <ChapterView
              key={chapter.id}
              chapter={chapter}
              onToggleProblem={onToggleProblem}
              hidePremium={hidePremium}
              hideCompleted={hideCompleted}
              listFilter={listFilter}
              levelFilter={levelFilter}
            />
          ))}
        </Box>
      )}
    </Box>
  );
};

export default TopicTabStructured;
