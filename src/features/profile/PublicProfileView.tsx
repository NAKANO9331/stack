"use client";

import { Box, LinearProgress, Link, Typography } from '@mui/material';
import { topics } from '@/data/topics';
import { levelMeta } from '@/lib/problemCategories';
import { numeric } from '@/theme';
import { heatColor, type PublicStats } from './stats';

const heading = { fontSize: '0.9rem', fontWeight: 600, color: 'text.secondary', mt: 5, mb: 1.5 } as const;
const CELL = 11;
const STEP = 14;

interface Props {
  handle: string;
  stats: PublicStats;
  recent: { id: string; number: string; title: string; url: string; day: string }[];
}

/** 公開歷程頁：任何人都能看，只有彙整後的數字與已完成的題目 */
export default function PublicProfileView({ handle, stats, recent }: Props) {
  const nameOf = new Map(topics.map((t) => [t.id, t.name]));
  const weeks = Math.ceil(stats.days.length / 7);
  const active = stats.days.filter((d) => d.count > 0).length;

  return (
    <Box sx={{ maxWidth: 880, mx: 'auto', px: { xs: 2, md: 4 }, py: { xs: 3, md: 5 } }}>
      <Typography component="h1" sx={{ fontSize: '1.75rem', fontWeight: 700, letterSpacing: '-0.02em' }}>{handle} 的刷題歷程</Typography>
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: { xs: 3, md: 7 }, mt: 3 }}>
        {[
          { label: '已完成', value: stats.completed, unit: '題' },
          { label: '複習', value: stats.reviews, unit: '次' },
          { label: '目前連續', value: stats.streak.current, unit: '天' },
          { label: '最長連續', value: stats.streak.longest, unit: '天' },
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
      <Typography sx={{ ...numeric, fontSize: '0.9rem', color: 'text.secondary', mt: 1.5 }}>
        {stats.levels.map((l) => `${levelMeta(l.level)?.label} ${l.completed}`).join(' · ')}
      </Typography>

      <Typography component="h2" sx={heading}>最近一年練習了 {active} 天</Typography>
      {/* 窄螢幕時可左右捲動，預設停在最近的日期 */}
      <Box tabIndex={0} role="region" aria-label="每日題數" sx={{ overflowX: 'auto', display: 'flex', flexDirection: 'row-reverse', justifyContent: { md: 'flex-end' } }}>
        <svg width={weeks * STEP} height={7 * STEP} role="img" aria-label={`最近一年練習了 ${active} 天`} style={{ flexShrink: 0 }}>
          {stats.days.map((d, i) => (
            <rect key={d.day} x={Math.floor(i / 7) * STEP} y={(i % 7) * STEP} width={CELL} height={CELL} rx={2.5} fill={heatColor(d.count)}>
              <title>{`${d.day}：${d.count} 題`}</title>
            </rect>
          ))}
        </svg>
      </Box>

      <Typography component="h2" sx={heading}>主題</Typography>
      {stats.topics.map((t) => (
        <Box
          key={t.topicId}
          sx={{ display: 'grid', gridTemplateColumns: { xs: 'minmax(0, 1fr) auto', sm: 'minmax(0, 1fr) 200px 80px' }, gap: 2, alignItems: 'center', py: 1 }}
        >
          <Typography noWrap sx={{ fontSize: '0.95rem' }}>{nameOf.get(t.topicId)}</Typography>
          <LinearProgress aria-hidden variant="determinate" value={(t.completed / t.total) * 100} sx={{ height: 4, display: { xs: 'none', sm: 'block' } }} />
          <Typography sx={{ ...numeric, fontSize: '0.85rem', color: 'text.secondary', textAlign: 'right' }}>{t.completed} / {t.total}</Typography>
        </Box>
      ))}

      {recent.length > 0 && (
        <>
          <Typography component="h2" sx={heading}>最近完成</Typography>
          <Box component="ul" sx={{ m: 0, p: 0, listStyle: 'none' }}>
            {recent.map((p) => (
              <Box component="li" key={p.id} sx={{ display: 'flex', gap: 2, py: 1, alignItems: 'baseline' }}>
                <Typography sx={{ ...numeric, fontSize: '0.85rem', color: 'text.secondary', width: 40, flexShrink: 0 }}>{p.number}</Typography>
                <Link href={p.url} target="_blank" rel="noopener noreferrer" color="text.primary" underline="hover" noWrap sx={{ flex: 1, fontSize: '0.95rem' }}>{p.title}</Link>
                <Typography sx={{ ...numeric, fontSize: '0.85rem', color: 'text.secondary', flexShrink: 0 }}>{p.day.replaceAll('-', '/')}</Typography>
              </Box>
            ))}
          </Box>
        </>
      )}
    </Box>
  );
}
