'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Box, Collapse, List, ListItemButton, Typography } from '@mui/material';
import { ExpandMore, ChevronRight } from '@mui/icons-material';
import { learnNav, lessonHref, topicHref, RECOGNIZER_HREF, findNodeOfLesson } from '@/data/patterns/nav';

const rowSx = { py: 0.5, px: 1.25, gap: 1 } as const;

/** 學習模組的次級導覽：入口（路線、辨識器）＋ 階段 → 主題 → 課程；只展開目前所在的主題 */
export default function LearnNav({ onNavigate }: { onNavigate?: () => void }) {
  const pathname = usePathname();

  // 目前所在的主題：課程頁看課程所屬的節點，主題頁直接看網址
  const lessonId = /^\/patterns\/([^/]+)$/.exec(pathname)?.[1];
  const currentTopic =
    /^\/patterns\/topic\/([^/]+)$/.exec(pathname)?.[1] ??
    (lessonId ? findNodeOfLesson(lessonId)?.topic ?? undefined : undefined);

  const [open, setOpen] = useState<Record<string, boolean>>(currentTopic ? { [currentTopic]: true } : {});
  useEffect(() => {
    if (currentTopic) setOpen((o) => (o[currentTopic] ? o : { ...o, [currentTopic]: true }));
  }, [currentTopic]);

  const activeSx = (active: boolean) => ({
    color: active ? 'primary.main' : 'text.primary',
    fontWeight: active ? 600 : 500,
  });

  return (
    <Box component="nav" aria-label="學習導覽" sx={{ py: 1 }}>
      <List dense disablePadding>
        <ListItemButton component={Link} href="/patterns" selected={pathname === '/patterns'} onClick={onNavigate} sx={rowSx}>
          <Typography variant="body2" sx={activeSx(pathname === '/patterns')}>
            學習路線
          </Typography>
        </ListItemButton>
        <ListItemButton component={Link} href={RECOGNIZER_HREF} selected={pathname === RECOGNIZER_HREF} onClick={onNavigate} sx={rowSx}>
          <Typography variant="body2" sx={activeSx(pathname === RECOGNIZER_HREF)}>
            題型辨識器
          </Typography>
        </ListItemButton>
      </List>

      {learnNav.stages.map((stage) => (
        <Box key={stage.id} sx={{ mt: 2 }}>
          <Typography variant="caption" sx={{ display: 'block', px: 2.5, pb: 0.5, color: 'text.secondary', fontWeight: 600 }}>
            {stage.title}
          </Typography>
          <List dense disablePadding>
            {stage.nodes.map((node) => {
              if (!node.topic) {
                // 規劃中：沒有課程，點了去看現有文章
                return (
                  <ListItemButton
                    key={node.id}
                    component={Link}
                    href={node.fallback?.href ?? '/patterns'}
                    onClick={onNavigate}
                    sx={rowSx}
                  >
                    <Typography variant="body2" sx={{ flexGrow: 1, color: 'text.secondary' }}>
                      {node.title}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      規劃中
                    </Typography>
                  </ListItemButton>
                );
              }
              const isOpen = !!open[node.topic];
              const topicActive = pathname === topicHref(node.topic);
              return (
                <React.Fragment key={node.id}>
                  <Box sx={{ display: 'flex', alignItems: 'center' }}>
                    <ListItemButton
                      component={Link}
                      href={topicHref(node.topic)}
                      selected={topicActive}
                      onClick={onNavigate}
                      sx={{ ...rowSx, flexGrow: 1, minWidth: 0 }}
                    >
                      <Typography variant="body2" noWrap sx={{ flexGrow: 1, ...activeSx(topicActive || currentTopic === node.topic) }}>
                        {node.title}
                      </Typography>
                      <Typography variant="caption" color="text.secondary" sx={{ fontVariantNumeric: 'tabular-nums' }}>
                        {node.lessons.length} 課
                      </Typography>
                    </ListItemButton>
                    <Box
                      component="button"
                      type="button"
                      aria-label={`${isOpen ? '收合' : '展開'}${node.title}的課程`}
                      aria-expanded={isOpen}
                      onClick={() => setOpen((o) => ({ ...o, [node.topic!]: !isOpen }))}
                      sx={{
                        border: 0,
                        background: 'none',
                        cursor: 'pointer',
                        color: 'text.secondary',
                        display: 'flex',
                        p: 0.5,
                        mr: 1,
                        borderRadius: 1,
                        '&:hover': { backgroundColor: 'action.hover' },
                      }}
                    >
                      {isOpen ? <ExpandMore fontSize="small" /> : <ChevronRight fontSize="small" />}
                    </Box>
                  </Box>
                  <Collapse in={isOpen} timeout="auto" unmountOnExit>
                    <List dense disablePadding>
                      {node.lessons.map((lesson, i) => {
                        const active = pathname === lessonHref(lesson.id);
                        return (
                          <ListItemButton
                            key={lesson.id}
                            component={Link}
                            href={lessonHref(lesson.id)}
                            selected={active}
                            onClick={onNavigate}
                            sx={{ ...rowSx, pl: 3.5 }}
                          >
                            <Typography
                              component="span"
                              variant="caption"
                              sx={{ width: 14, color: active ? 'primary.main' : 'text.secondary', fontVariantNumeric: 'tabular-nums' }}
                            >
                              {i + 1}
                            </Typography>
                            <Typography variant="body2" noWrap sx={activeSx(active)}>
                              {lesson.title}
                            </Typography>
                          </ListItemButton>
                        );
                      })}
                    </List>
                  </Collapse>
                </React.Fragment>
              );
            })}
          </List>
        </Box>
      ))}
    </Box>
  );
}
