"use client";

import React, { useState, useMemo } from 'react';
import {
  Box,
  Typography,
  Paper,
  ToggleButtonGroup,
  ToggleButton,
  Chip,
  Card,
  CardContent,
} from '@mui/material';
import {
  TrendingUp as TrendingUpIcon,
  Speed as SpeedIcon,
  CheckCircle as CheckCircleIcon,
} from '@mui/icons-material';
import { BarChart } from '@mui/x-charts/BarChart';
import { LineChart } from '@mui/x-charts/LineChart';
import { PieChart } from '@mui/x-charts/PieChart';
import { Topic, splitTopicTitle } from '../data/topics';
import { TopicProgress, Problem } from '../types';
import { completedProblems as completedList } from '../lib/progress';
import { lastDays, localDay, streaks } from '../lib/dates';

const RANGE_DAYS = { '7d': 7, '30d': 30, '90d': 90 } as const;
const PIE_COLORS = ['#0071e3', '#2997ff', '#5ac8fa', '#ff9500', '#ff2d55', '#ff3b30', '#34c759', '#30b0c7', '#8e4ec6', '#a2845e', '#5856d6', '#8e8e93'];

interface AnalyticsProps {
  topics: Topic[];
  topicProgress: TopicProgress[];
}

const Analytics: React.FC<AnalyticsProps> = ({ topics, topicProgress }) => {
  const [timeRange, setTimeRange] = useState<'7d' | '30d' | '90d' | 'all'>('30d');

  // Get all completed problems
  const getAllCompletedProblems = useMemo(() => {
    const completedProblems: (Problem & { topicTitle: string, topicId: number })[] = [];

    topics.forEach(topic => {
      const topicData = topicProgress.find(tp => tp.topicId === topic.id);
      if (!topicData) return;

      completedList(topicData).forEach(problem => {
        if (problem.completedAt) {
          completedProblems.push({
            ...problem,
            topicTitle: topic.title,
            topicId: topic.id
          });
        }
      });
    });

    return completedProblems.sort((a, b) =>
      new Date(a.completedAt!).getTime() - new Date(b.completedAt!).getTime()
    );
  }, [topics, topicProgress]);

  // Filter problems by time range
  const filteredProblems = useMemo(() => {
    if (timeRange === 'all') return getAllCompletedProblems;

    // 以日曆日計算，和下方折線圖涵蓋同樣的日期
    const [firstDay] = lastDays(RANGE_DAYS[timeRange]);
    return getAllCompletedProblems.filter((p) => localDay(p.completedAt!) >= firstDay);
  }, [getAllCompletedProblems, timeRange]);

  // 每日完成題數
  const trend = useMemo(() => {
    if (timeRange === 'all') return null;
    const counts = new Map<string, number>();
    for (const p of filteredProblems) {
      const day = localDay(p.completedAt!);
      counts.set(day, (counts.get(day) ?? 0) + 1);
    }
    const days = lastDays(RANGE_DAYS[timeRange]);
    return { labels: days.map((d) => d.slice(5).replace('-', '/')), values: days.map((d) => counts.get(d) ?? 0) };
  }, [filteredProblems, timeRange]);

  const streak = useMemo(() => streaks(getAllCompletedProblems.map((p) => p.completedAt!)), [getAllCompletedProblems]);

  // Calculate statistics
  const totalInPeriod = filteredProblems.length;
  const avgPerDay = timeRange !== 'all' && totalInPeriod > 0
    ? (totalInPeriod / RANGE_DAYS[timeRange]).toFixed(1)
    : '0';

  const topicStats = useMemo(() => {
    const stats = topics.map(topic => {
      const count = filteredProblems.filter(p => p.topicId === topic.id).length;
      return {
        topic,
        count,
        percentage: totalInPeriod > 0 ? ((count / totalInPeriod) * 100).toFixed(0) : '0'
      };
    }).sort((a, b) => b.count - a.count);

    return stats.filter(s => s.count > 0);
  }, [topics, filteredProblems, totalInPeriod]);

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3, flexWrap: 'wrap', gap: 2 }}>
        <Typography variant="h5" sx={{ fontWeight: 700, color: 'text.primary' }}>
          分析
        </Typography>
        <ToggleButtonGroup
          value={timeRange}
          exclusive
          onChange={(_, value) => value && setTimeRange(value)}
          size="small"
        >
          <ToggleButton value="7d">7 天</ToggleButton>
          <ToggleButton value="30d">30 天</ToggleButton>
          <ToggleButton value="90d">90 天</ToggleButton>
          <ToggleButton value="all">全部</ToggleButton>
        </ToggleButtonGroup>
      </Box>

      {/* Summary Cards */}
      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: timeRange === 'all' ? 'repeat(2, minmax(0, 1fr))' : 'repeat(3, minmax(0, 1fr))' }, gap: 2, mb: 4 }}>
        <Box>
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
              <Typography variant="body2" color="text.secondary">期間完成</Typography>
              <TrendingUpIcon sx={{ color: 'primary.main', fontSize: 20 }} />
            </Box>
            <Typography variant="h4" sx={{ fontWeight: 700, color: 'text.primary' }}>
              {totalInPeriod}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              題
            </Typography>
          </Paper>
        </Box>

        {timeRange !== 'all' && (
          <Box>
            <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2" color="text.secondary">每日平均</Typography>
                <SpeedIcon sx={{ color: 'warning.main', fontSize: 20 }} />
              </Box>
              <Typography variant="h4" sx={{ fontWeight: 700, color: 'text.primary' }}>
                {avgPerDay}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                題／天
              </Typography>
            </Paper>
          </Box>
        )}

        <Box>
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
              <Typography variant="body2" color="text.secondary">累計完成</Typography>
              <CheckCircleIcon sx={{ color: 'success.main', fontSize: 20 }} />
            </Box>
            <Typography variant="h4" sx={{ fontWeight: 700, color: 'text.primary' }}>
              {getAllCompletedProblems.length}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              全部時間
            </Typography>
          </Paper>
        </Box>
      </Box>

      {/* Charts */}
      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', lg: 'repeat(2, minmax(0, 1fr))' }, gap: 2, mb: 4 }}>
        {trend && (
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2, height: '100%' }}>
            <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>完成趨勢</Typography>
            <LineChart
              height={300}
              hideLegend
              xAxis={[{ data: trend.labels, scaleType: 'point' }]}
              yAxis={[{ min: 0, tickMinStep: 1 }]}
              grid={{ horizontal: true }}
              series={[{ data: trend.values, color: '#0071e3', showMark: trend.values.length <= 30, curve: 'linear', valueFormatter: (v) => `${v} 題` }]}
            />
          </Paper>
        )}

        {topicStats.length > 0 && (
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2, height: '100%' }}>
            <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>主題分布</Typography>
            <PieChart
              height={300}
              colors={PIE_COLORS}
              series={[{
                innerRadius: 50,
                data: topicStats.map((s) => ({ id: s.topic.id, value: s.count, label: splitTopicTitle(s.topic.title).name })),
                valueFormatter: ({ value }) => `${value} 題`,
              }]}
              slotProps={{ legend: { sx: { fontSize: 12 } } }}
            />
          </Paper>
        )}

        {topicStats.length > 0 && (
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2, height: '100%' }}>
            <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>主題比較</Typography>
            <BarChart
              height={300}
              layout="horizontal"
              hideLegend
              yAxis={[{ data: topicStats.slice(0, 8).map((s) => splitTopicTitle(s.topic.title).name), scaleType: 'band', width: 170 }]}
              xAxis={[{ min: 0, tickMinStep: 1 }]}
              grid={{ vertical: true }}
              series={[{ data: topicStats.slice(0, 8).map((s) => s.count), color: '#0071e3', valueFormatter: (v) => `${v} 題` }]}
            />
          </Paper>
        )}

        {getAllCompletedProblems.length > 0 && (
          <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2, height: '100%' }}>
            <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>連續天數</Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3, justifyContent: 'center', height: 250 }}>
              {[
                { label: '目前連續', value: streak.current, color: streak.current > 0 ? 'success.main' : 'text.secondary' },
                { label: '最長連續', value: streak.longest, color: 'primary.main' },
              ].map((item) => (
                <Box key={item.label} sx={{ textAlign: 'center' }}>
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>{item.label}</Typography>
                  <Typography component="p" variant="h2" sx={{ fontWeight: 700, color: item.color }}>{item.value}</Typography>
                  <Typography variant="caption" color="text.secondary">天</Typography>
                </Box>
              ))}
            </Box>
          </Paper>
        )}
      </Box>

      {/* Topic Statistics */}
      {topicStats.length > 0 && (
        <Paper elevation={0} sx={{ p: 3, mb: 4, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
          <Typography variant="h6" sx={{ fontWeight: 600, mb: 3 }}>主題明細</Typography>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            {topicStats.map((stat, index) => (
              <Box
                key={stat.topic.id}
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 2,
                  p: 2,
                  backgroundColor: 'rgba(0, 113, 227, 0.03)',
                  borderRadius: 1,
                  border: '1px solid',
                  borderColor: 'divider',
                }}
              >
                <Chip
                  label={`#${index + 1}`}
                  size="small"
                  sx={{
                    backgroundColor: 'rgba(0, 113, 227, 0.15)',
                    color: 'primary.main',
                    fontWeight: 700,
                    fontSize: '0.7rem',
                    fontFamily: 'monospace',
                    minWidth: 40,
                  }}
                />
                <Typography variant="body2" sx={{ fontWeight: 600, flexGrow: 1 }}>
                  {splitTopicTitle(stat.topic.title).name}
                </Typography>
                <Chip
                  label={`${stat.count} 題`}
                  size="small"
                  sx={{ fontSize: '0.75rem' }}
                />
                <Chip
                  label={`${stat.percentage}%`}
                  size="small"
                  color="primary"
                  sx={{ fontSize: '0.75rem', fontWeight: 600 }}
                />
              </Box>
            ))}
          </Box>
        </Paper>
      )}

      {/* 最近完成 */}
      {filteredProblems.length > 0 && (
        <Paper elevation={0} sx={{ p: 3, backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
          <Typography variant="h6" sx={{ fontWeight: 600, mb: 3 }}>最近完成</Typography>
          <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: 'repeat(2, minmax(0, 1fr))', md: 'repeat(3, minmax(0, 1fr))', lg: 'repeat(4, minmax(0, 1fr))' }, gap: 2 }}>
            {filteredProblems.slice(-12).reverse().map((problem, index) => (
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
                  <Box sx={{ display: 'flex', gap: 0.5, mb: 1, flexWrap: 'wrap', minWidth: 0 }}>
                    <Chip
                      label={`#${String(problem.number)}`}
                      size="small"
                      sx={{
                        backgroundColor: 'rgba(0, 113, 227, 0.15)',
                        color: 'primary.main',
                        fontWeight: 700,
                        fontSize: '0.65rem',
                        fontFamily: 'monospace',
                        height: 18,
                        maxWidth: '100%',
                      }}
                    />
                    <Chip
                      label={splitTopicTitle(topics.find(t => t.id === problem.topicId)?.title ?? '未知主題').name}
                      size="small"
                      sx={{
                        fontSize: '0.65rem',
                        height: 18,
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
                    variant="caption"
                    sx={{
                      fontWeight: 500,
                      mb: 0.5,
                      display: 'block',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap',
                      minWidth: 0,
                    }}
                  >
                    {problem.title}
                  </Typography>
                  <Typography
                    variant="caption"
                    color="text.secondary"
                    sx={{
                      fontSize: '0.7rem',
                      mt: 'auto',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      whiteSpace: 'nowrap',
                      minWidth: 0,
                    }}
                  >
                    {new Date(problem.completedAt!).toLocaleDateString('zh-TW', {
                      month: 'short',
                      day: 'numeric',
                      hour: '2-digit',
                      minute: '2-digit'
                    })}
                  </Typography>
                </CardContent>
              </Card>
            ))}
          </Box>
        </Paper>
      )}

      {filteredProblems.length === 0 && (
        <Paper elevation={0} sx={{ p: 6, textAlign: 'center', backgroundColor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2 }}>
          <Typography variant="body1" color="text.secondary">
            這段期間還沒有完成的題目
          </Typography>
        </Paper>
      )}
    </Box>
  );
};

export default Analytics;
