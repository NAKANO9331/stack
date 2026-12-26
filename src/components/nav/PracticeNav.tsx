'use client';

import React from 'react';
import { Box, List, ListItemButton, Tooltip, Typography } from '@mui/material';
import { Topic, splitTopicTitle } from '@/data/topics';
import { numeric } from '@/theme';
import type { TopicProgress } from '@/types';
import { topicStats } from '@/lib/progress';

interface PracticeNavProps {
  topics: Topic[];
  topicProgress: TopicProgress[];
  activeTab: string | number;
  onSelect: (topicId: number) => void;
}

/** 刷題模組的次級導覽：全部完成度 ＋ 各主題（編號、名稱、完成題數與進度條） */
export default function PracticeNav({ topics, topicProgress, activeTab, onSelect }: PracticeNavProps) {
  const stats = topics.map((t) => topicStats(topicProgress.find((p) => p.topicId === t.id)));
  const done = stats.reduce((s, x) => s + x.completed, 0);
  const total = stats.reduce((s, x) => s + x.total, 0);

  return (
    <Box component="nav" aria-label="刷題主題" sx={{ py: 1 }}>
      {total > 0 && (
        <Box sx={{ px: 2.5, pb: 1.5 }}>
          <Typography variant="caption" color="text.secondary" sx={numeric}>
            全部主題　{done} / {total}
          </Typography>
          <Box sx={{ mt: 0.75, height: 4, borderRadius: 980, bgcolor: 'divider', overflow: 'hidden' }}>
            <Box sx={{ height: '100%', width: `${(done / total) * 100}%`, bgcolor: 'primary.main' }} />
          </Box>
        </Box>
      )}
      <List dense disablePadding>
        {topics.map((topic, i) => {
          const { completed, total: n, percentage } = stats[i];
          const active = activeTab === topic.id;
          return (
            <ListItemButton
              key={topic.id}
              selected={active}
              onClick={() => onSelect(topic.id)}
              sx={{ py: 0.75, px: 1.25, flexDirection: 'column', alignItems: 'stretch' }}
            >
              <Tooltip title={topic.title} placement="right" arrow enterDelay={600}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Typography component="span" sx={{ ...numeric, fontSize: '0.7rem', width: 18, color: active ? 'primary.main' : 'text.secondary' }}>
                    {String(topic.id).padStart(2, '0')}
                  </Typography>
                  <Typography
                    variant="body2"
                    noWrap
                    sx={{ flexGrow: 1, fontWeight: active ? 600 : 500, color: active ? 'primary.main' : 'text.primary' }}
                  >
                    {splitTopicTitle(topic.title).name}
                  </Typography>
                  {n > 0 && (
                    <Typography component="span" sx={{ ...numeric, fontSize: '0.68rem', color: completed > 0 ? 'success.main' : 'text.secondary' }}>
                      {completed}/{n}
                    </Typography>
                  )}
                </Box>
              </Tooltip>
              {n > 0 && (
                <Box sx={{ mt: 0.5, ml: 3.25, height: 3, borderRadius: 980, bgcolor: 'divider', overflow: 'hidden' }}>
                  <Box sx={{ height: '100%', width: `${percentage}%`, bgcolor: 'success.main' }} />
                </Box>
              )}
            </ListItemButton>
          );
        })}
      </List>
    </Box>
  );
}
