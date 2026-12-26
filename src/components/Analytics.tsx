"use client";

import { useMemo, useState } from 'react';
import { Box, ToggleButton, ToggleButtonGroup, Typography } from '@mui/material';
import { BarChart } from '@mui/x-charts/BarChart';
import { UNKNOWN_AT } from '@/features/journal/model';
import { useProblemRecords } from '@/features/journal/useJournal';
import ProblemRow from '@/features/practice/ProblemRow';
import type { TopicProgress } from '../types';
import { lastDays, localDay, streaks } from '../lib/dates';
import { allProblems } from '../lib/progress';
import { numeric } from '../theme';

const RANGES = [7, 30, 90] as const;
const RECENT = 10;

/** 分析：每天做了幾題（新題與複習都算）、連續天數、最近做過的題目 */
export default function Analytics({ topicProgress }: { topicProgress: TopicProgress[] }) {
  const [range, setRange] = useState<(typeof RANGES)[number]>(30);
  const records = useProblemRecords();

  const { perDay, streak, recent } = useMemo(() => {
    const known = [...records.values()].filter((r) => r.last.at !== UNKNOWN_AT);
    // 同一題同一天重做多次只算一題
    const perDay = new Map<string, Set<string>>();
    for (const r of known)
      for (const a of r.attempts) {
        if (a.at === UNKNOWN_AT) continue;
        const day = localDay(a.at);
        perDay.set(day, (perDay.get(day) ?? new Set()).add(a.problemId));
      }
    return {
      perDay,
      streak: streaks(known.flatMap((r) => r.attempts.map((a) => a.at)).filter((at) => at !== UNKNOWN_AT)),
      recent: known.sort((a, b) => (a.last.at < b.last.at ? 1 : -1)).map((r) => r.last.problemId),
    };
  }, [records]);

  const days = lastDays(range);
  const values = days.map((d) => perDay.get(d)?.size ?? 0);
  const byId = useMemo(() => new Map(topicProgress.flatMap(allProblems).map((p) => [p.id, p])), [topicProgress]);
  const recentProblems = recent.flatMap((id) => byId.get(id) ?? []).slice(0, RECENT);

  return (
    <Box sx={{ maxWidth: 880, mx: 'auto', px: { xs: 2, md: 4 }, py: { xs: 3, md: 5 } }}>
      <Box component="h1" sx={{ position: 'absolute', width: 1, height: 1, overflow: 'hidden', clip: 'rect(0 0 0 0)' }}>分析</Box>
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: { xs: 4, md: 7 } }}>
        {[
          { label: `最近 ${range} 天`, value: values.reduce((a, b) => a + b, 0), unit: '題' },
          { label: '目前連續', value: streak.current, unit: '天' },
          { label: '最長連續', value: streak.longest, unit: '天' },
        ].map((m) => (
          <Box key={m.label}>
            <Typography sx={{ fontSize: '0.85rem', color: 'text.secondary' }}>{m.label}</Typography>
            <Typography sx={{ ...numeric, fontSize: '2rem', fontWeight: 700, lineHeight: 1.3 }}>
              {m.value}
              <Box component="span" sx={{ fontSize: '0.9rem', fontWeight: 500, color: 'text.secondary', ml: 0.5 }}>{m.unit}</Box>
            </Typography>
          </Box>
        ))}
      </Box>

      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mt: 5, mb: 1 }}>
        <Typography component="h2" sx={{ fontSize: '0.9rem', fontWeight: 600, color: 'text.secondary' }}>每日題數</Typography>
        <ToggleButtonGroup exclusive size="small" value={range} onChange={(_e, v) => v && setRange(v)} aria-label="期間">
          {RANGES.map((r) => <ToggleButton key={r} value={r} sx={{ px: 1.5, py: 0.25 }}>{r} 天</ToggleButton>)}
        </ToggleButtonGroup>
      </Box>
      <BarChart
        height={220}
        hideLegend
        margin={{ left: 0, right: 0 }}
        xAxis={[{ data: days.map((d) => d.slice(5).replace('-', '/')), scaleType: 'band', categoryGapRatio: 0.35, disableTicks: true }]}
        yAxis={[{ min: 0, max: Math.max(4, ...values), tickMinStep: 1, width: 24, disableLine: true, disableTicks: true }]}
        grid={{ horizontal: true }}
        borderRadius={3}
        series={[{ data: values, color: '#0071e3', valueFormatter: (v) => `${v} 題` }]}
      />

      {recentProblems.length > 0 && (
        <Box component="section" aria-label="最近做過" sx={{ mt: 5 }}>
          <Typography component="h2" sx={{ fontSize: '0.9rem', fontWeight: 600, color: 'text.secondary', mb: 0.5 }}>最近做過</Typography>
          <Box component="ul" sx={{ m: 0, p: 0 }}>{recentProblems.map((p) => <ProblemRow key={p.id} problem={p} />)}</Box>
        </Box>
      )}
    </Box>
  );
}
