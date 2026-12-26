"use client";

import React, { useState } from 'react';
import {
  Box,
  Typography,
  Paper,
  LinearProgress,
  Chip,
  Card,
  CardContent,
} from '@mui/material';
import {
  CheckCircle as CheckCircleIcon,
  Schedule as ScheduleIcon,
  Assessment as AssessmentIcon,
  TrendingUp as TrendingUpIcon,
} from '@mui/icons-material';
import { Topic, splitTopicTitle } from '../data/topics';
import { TopicProgress, Problem } from '../types';
import { allProblems } from '../lib/progress';
import CategoryProgress from './CategoryProgress';
import { PROBLEM_CATEGORIES, inCategory, type ProblemCategory } from '@/lib/problemCategories';

interface DashboardProps {
  topics: Topic[];
  topicProgress: TopicProgress[];
}

const Dashboard: React.FC<DashboardProps> = ({ topics, topicProgress }) => {
  // 目前檢視的分類（難度或題單）；null 表示全部
  const [category, setCategory] = useState<ProblemCategory | null>(null);
  const inView = (p: Problem) => category === null || inCategory(p.number, category);
  const categoryMeta = PROBLEM_CATEGORIES.find((c) => c.id === category);

  // 主題內的題數統計：只算目前分類的題目，同一題出現在多個章節以 id 去重
  const getTopicStats = (topic: Topic) => {
    const tp = topicProgress.find(t => t.topicId === topic.id);
    const done = new Map<string, boolean>();
    if (tp)
      for (const p of allProblems(tp))
        if (inView(p)) done.set(String(p.id), !!p.completed || !!done.get(String(p.id)));
    const total = done.size;
    const completed = [...done.values()].filter(Boolean).length;
    return { completed, total, percentage: total > 0 ? (completed / total) * 100 : 0 };
  };

  const getOverallStats = () => {
    let totalProblems = 0;
    let totalCompleted = 0;
    topics.forEach(topic => {
      const { completed, total } = getTopicStats(topic);
      totalProblems += total;
      totalCompleted += completed;
    });
    return { totalProblems, totalCompleted, totalInProgress: totalProblems - totalCompleted };
  };

  // Get recently completed problems
  const getRecentCompletedProblems = () => {
    const recentProblems: (Problem & { topicTitle: string })[] = [];

    topics.forEach(topic => {
      const topicData = topicProgress.find(tp => tp.topicId === topic.id);
      if (!topicData) return;

      const seen = new Set<string>();
      allProblems(topicData).forEach(problem => {
        if (!problem.completed || seen.has(String(problem.id)) || !inView(problem)) return;
        seen.add(String(problem.id));
        if (problem.completedAt) {
          recentProblems.push({ ...problem, topicTitle: topic.title });
        }
      });
    });

    return recentProblems
      .sort((a, b) => new Date(b.completedAt!).getTime() - new Date(a.completedAt!).getTime())
      .slice(0, 8);
  };

  const { totalProblems, totalCompleted, totalInProgress } = getOverallStats();
  const recentProblems = getRecentCompletedProblems();
  const completionPercentage = totalProblems > 0 ? (totalCompleted / totalProblems) * 100 : 0;

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Typography variant="h5" sx={{ fontWeight: 700, mb: 3, color: 'text.primary' }}>
        總覽
      </Typography>

      <CategoryProgress topicProgress={topicProgress} selected={category} onSelect={setCategory} />

      {categoryMeta && (
        <Typography variant="body2" sx={{ mb: 2, color: 'text.secondary' }}>
          目前只看「
          <Box component="span" sx={{ color: categoryMeta.color, fontWeight: 600 }}>{categoryMeta.label}</Box>
          」的題目
        </Typography>
      )}

      {/* Summary Cards */}
      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, minmax(0, 1fr))', md: 'repeat(4, minmax(0, 1fr))' }, gap: 2, mb: 4 }}>
        <Box>
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
              <Typography variant="body2" color="text.secondary">整體進度</Typography>
              <AssessmentIcon sx={{ color: 'primary.main', fontSize: 20 }} />
            </Box>
            <Typography variant="h4" sx={{ fontWeight: 700, color: 'text.primary', mb: 1 }}>
              {completionPercentage.toFixed(1)}%
            </Typography>
            <LinearProgress
              variant="determinate"
              value={completionPercentage}
              sx={{
                height: 4,
                borderRadius: 1,
                backgroundColor: 'rgba(178, 80, 0, 0.1)',
                '& .MuiLinearProgress-bar': {
                  background: 'linear-gradient(90deg, #0071e3 0%, #2997ff 100%)',
                }
              }}
            />
          </Paper>
        </Box>

        <Box>
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
              <Typography variant="body2" color="text.secondary">已完成</Typography>
              <CheckCircleIcon sx={{ color: 'success.main', fontSize: 20 }} />
            </Box>
            <Typography variant="h4" sx={{ fontWeight: 700, color: 'success.main' }}>
              {totalCompleted}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              共 {totalProblems} 題
            </Typography>
          </Paper>
        </Box>

        <Box>
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
              <Typography variant="body2" color="text.secondary">未完成</Typography>
              <ScheduleIcon sx={{ color: 'warning.main', fontSize: 20 }} />
            </Box>
            <Typography variant="h4" sx={{ fontWeight: 700, color: 'warning.main' }}>
              {totalInProgress}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              題待完成
            </Typography>
          </Paper>
        </Box>

        <Box>
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
              <Typography variant="body2" color="text.secondary">總題數</Typography>
              <TrendingUpIcon sx={{ color: 'info.main', fontSize: 20 }} />
            </Box>
            <Typography variant="h4" sx={{ fontWeight: 700, color: 'text.primary' }}>
              {totalProblems}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              跨 12 個主題，同題在不同主題分開計
            </Typography>
          </Paper>
        </Box>
      </Box>

      {/* 各主題進度 */}
      <Paper elevation={0} sx={{ p: 3, mb: 4, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
        <Typography variant="h6" sx={{ fontWeight: 600, mb: 3 }}>各主題進度</Typography>
        <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, minmax(0, 1fr))', md: 'repeat(3, minmax(0, 1fr))' }, gap: 2 }}>
          {topics.map(topic => {
            const stats = getTopicStats(topic);
            if (category !== null && stats.total === 0) return null;
            return (
              <Box key={topic.id}>
                <Box sx={{ p: 2, backgroundColor: 'rgba(0, 113, 227, 0.03)', borderRadius: 1, border: '1px solid', borderColor: 'divider' }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1.5 }}>
                    <Chip
                      label={`#${topic.id}`}
                      size="small"
                      sx={{
                        backgroundColor: 'rgba(0, 113, 227, 0.15)',
                        color: 'primary.main',
                        fontWeight: 700,
                        fontSize: '0.7rem',
                        fontFamily: 'monospace',
                      }}
                    />
                    <Typography variant="body2" sx={{ fontWeight: 600, flexGrow: 1 }}>
                      {splitTopicTitle(topic.title).name}
                    </Typography>
                  </Box>
                  <Box sx={{ mb: 0.5 }}>
                    <LinearProgress
                      variant="determinate"
                      value={stats.percentage}
                      sx={{
                        height: 4,
                        borderRadius: 1,
                        backgroundColor: 'rgba(178, 80, 0, 0.1)',
                        '& .MuiLinearProgress-bar': {
                          background: 'linear-gradient(90deg, #0071e3 0%, #2997ff 100%)',
                        }
                      }}
                    />
                  </Box>
                  <Typography variant="caption" color="text.secondary">
                    {stats.completed} / {stats.total} ({stats.percentage.toFixed(0)}%)
                  </Typography>
                </Box>
              </Box>
            );
          })}
        </Box>
      </Paper>

      {/* 最近完成 */}
      <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
        <Typography variant="h6" sx={{ fontWeight: 600, mb: 3 }}>最近完成</Typography>
        {recentProblems.length > 0 ? (
          <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, minmax(0, 1fr))', md: 'repeat(4, minmax(0, 1fr))' }, gap: 2 }}>
            {recentProblems.map((problem, index) => (
              <Card
                key={`${problem.id}-${index}`}
                elevation={0}
                sx={{
                  backgroundColor: 'rgba(0, 113, 227, 0.03)',
                  border: '1px solid',
                  borderColor: 'divider',
                  '&:hover': {
                    borderColor: 'primary.main',
                    backgroundColor: 'rgba(0, 113, 227, 0.08)',
                  },
                  transition: 'all 0.2s ease',
                  display: 'flex',
                  flexDirection: 'column',
                  height: '100%',
                  minWidth: 0,
                }}
              >
                <CardContent sx={{
                  flexGrow: 1,
                  display: 'flex',
                  flexDirection: 'column',
                  minWidth: 0,
                  overflow: 'hidden',
                }}>
                  <Box sx={{ display: 'flex', gap: 0.5, mb: 1.5, flexWrap: 'wrap', minWidth: 0 }}>
                    <Chip
                      label={`#${String(problem.number)}`}
                      size="small"
                      sx={{
                        backgroundColor: 'rgba(0, 113, 227, 0.15)',
                        color: 'primary.main',
                        fontWeight: 700,
                        fontSize: '0.65rem',
                        fontFamily: 'monospace',
                        height: 20,
                        maxWidth: '100%',
                      }}
                    />
                    <Chip
                      label={splitTopicTitle(problem.topicTitle).name}
                      size="small"
                      sx={{
                        fontSize: '0.65rem',
                        height: 20,
                        maxWidth: '100%',
                        '& .MuiChip-label': {
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap',
                        }
                      }}
                    />
                  </Box>
                  <Typography
                    variant="body2"
                    sx={{
                      fontWeight: 500,
                      mb: 1,
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      display: '-webkit-box',
                      WebkitLineClamp: 2,
                      WebkitBoxOrient: 'vertical',
                      wordBreak: 'break-word',
                      minWidth: 0,
                    }}
                  >
                    {problem.title}
                  </Typography>
                  <Typography
                    variant="caption"
                    color="text.secondary"
                    sx={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 0.5,
                      mt: 'auto',
                      minWidth: 0,
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap',
                    }}
                  >
                    <CheckCircleIcon sx={{ fontSize: 12, color: 'success.main', flexShrink: 0 }} />
                    <span style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {new Date(problem.completedAt!).toLocaleDateString('zh-TW', {
                        month: 'short',
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                      })}
                    </span>
                  </Typography>
                </CardContent>
              </Card>
            ))}
          </Box>
        ) : (
          <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center', py: 4 }}>
            No completed problems yet
          </Typography>
        )}
      </Paper>
    </Box>
  );
};

export default Dashboard;
