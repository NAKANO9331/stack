"use client";

import React, { useState, useEffect, useCallback, useRef, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import {
  Dialog,
  DialogContent,
  TextField,
  List,
  ListItem,
  ListItemButton,
  Box,
  Typography,
  InputAdornment,
  Chip,
  IconButton,
  ListSubheader,
  Tooltip,
  Paper,
  useTheme,
  useMediaQuery,
} from '@mui/material';
import {
  Search as SearchIcon,
  Close as CloseIcon,
  Article as ArticleIcon,
  Code as CodeIcon,
  NorthEast as OpenIcon,
} from '@mui/icons-material';
import Fuse from 'fuse.js';
import type { SearchArticle, SearchIndex } from '@/types/search';
import type { ProblemIndex, SearchProblem } from '@/types/problemSearch';
import { useLayout } from '@/contexts/LayoutContext';
import { requestProblemFocus } from '@/lib/problemFocus';
import { levelMeta } from '@/lib/problemCategories';
import { topics, splitTopicTitle } from '@/data/topics';
import ProblemListTags from './ProblemListTags';

/** 文章與題目共用一個結果清單，方便用方向鍵一路往下選 */
type ResultItem =
  | { kind: 'article'; key: string; article: SearchArticle }
  | { kind: 'problem'; key: string; problem: SearchProblem };

const MAX_ARTICLES = 6;
const MAX_PROBLEMS = 8;

/** 「1456」「#1456」「lc1456」都當作題號查詢 */
function parseNumberQuery(q: string): string | null {
  const m = q.trim().match(/^(?:#|lc\s*)?(\d{1,4})$/i);
  return m ? m[1] : null;
}

const topicName = (id: number) => {
  const topic = topics.find((t) => t.id === id);
  return topic ? splitTopicTitle(topic.title).name : `主題 ${id}`;
};

interface SearchBarProps {
  open: boolean;
  onClose: () => void;
}

const ArticleRow: React.FC<{ article: SearchArticle; selected: boolean }> = ({ article, selected }) => (
  <>
    <ArticleIcon sx={{ mr: 2, color: 'text.secondary', fontSize: 20, alignSelf: 'flex-start', mt: 0.25 }} />
    <Box sx={{ flexGrow: 1, minWidth: 0 }}>
      <Typography
        variant="body1"
        sx={{ fontWeight: selected ? 600 : 500, color: selected ? 'primary.main' : 'text.primary', mb: 0.5 }}
      >
        {article.title}
      </Typography>
      <Typography
        variant="body2"
        color="text.secondary"
        sx={{
          overflow: 'hidden',
          textOverflow: 'ellipsis',
          display: '-webkit-box',
          WebkitLineClamp: 2,
          WebkitBoxOrient: 'vertical',
          mb: 1,
        }}
      >
        {article.description || article.excerpt}
      </Typography>
      <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
        {article.tags.slice(0, 3).map((tag, tagIndex) => (
          <Chip key={tagIndex} label={tag} size="small" sx={{ height: 20, fontSize: '0.7rem' }} />
        ))}
      </Box>
    </Box>
  </>
);

const ProblemRow: React.FC<{ problem: SearchProblem; selected: boolean }> = ({ problem, selected }) => {
  const level = levelMeta(problem.lv);
  const more = problem.o?.length ?? 0;
  return (
    <>
      <CodeIcon sx={{ mr: 2, color: 'text.secondary', fontSize: 20, alignSelf: 'flex-start', mt: 0.25 }} />
      <Box sx={{ flexGrow: 1, minWidth: 0, pr: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 1, flexWrap: 'wrap', mb: 0.25 }}>
          <Typography component="span" sx={{ fontSize: '0.8rem', color: 'text.secondary', fontVariantNumeric: 'tabular-nums' }}>
            #{problem.n}
          </Typography>
          <Typography
            component="span"
            variant="body1"
            sx={{ fontWeight: selected ? 600 : 500, color: selected ? 'primary.main' : 'text.primary' }}
          >
            {problem.t}
          </Typography>
          {level && (
            <Typography component="span" sx={{ fontSize: '0.75rem', fontWeight: 600, color: level.color }}>
              {level.label}
            </Typography>
          )}
          {problem.p && (
            <Typography component="span" sx={{ fontSize: '0.75rem', color: '#b25000' }}>
              Premium
            </Typography>
          )}
        </Box>
        <Typography variant="body2" color="text.secondary" noWrap>
          {String(problem.tp).padStart(2, '0')} {topicName(problem.tp)} · {problem.chapter}
          {more > 0 ? `（另有 ${more} 個主題）` : ''}
        </Typography>
        <ProblemListTags number={problem.n} className="plist-tags-card" />
      </Box>
    </>
  );
};

const SearchBar: React.FC<SearchBarProps> = ({ open, onClose }) => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'), {
    noSsr: true,
  });
  const router = useRouter();

  const { setActiveTab } = useLayout();

  const [query, setQuery] = useState('');
  const [results, setResults] = useState<ResultItem[]>([]);
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [fuse, setFuse] = useState<Fuse<SearchArticle> | null>(null);
  const [problems, setProblems] = useState<SearchProblem[] | null>(null);

  const inputRef = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLUListElement>(null);

  // 載入搜尋索引
  useEffect(() => {
    fetch('/search-index.json')
      .then(res => res.json())
      .then((data: SearchIndex) => {
        // 包含所有文章（含草稿）以提供完整搜尋結果
        const articles = data.articles;

        // 初始化 Fuse.js
        const fuseInstance = new Fuse(articles, {
          keys: [
            { name: 'title', weight: 0.5 },
            { name: 'tags', weight: 0.3 },
            { name: 'description', weight: 0.15 },
            { name: 'excerpt', weight: 0.05 },
          ],
          threshold: 0.4,              // 放寬匹配閾值（0.3 -> 0.4）
          distance: 100,               // 增加搜尋距離
          includeScore: true,
          includeMatches: true,
          ignoreLocation: true,        // 忽略匹配位置
          minMatchCharLength: 1,       // 降低最小匹配長度（2 -> 1）
          findAllMatches: true,        // 找出所有匹配
          useExtendedSearch: false,    // 不使用擴展搜尋語法
          isCaseSensitive: false,      // 不區分大小寫
        });

        setFuse(fuseInstance);
      })
      .catch(err => {
        console.error('Failed to load search index:', err);
      });
  }, []);

  // 題目索引比較大，第一次打開搜尋框時才載入
  useEffect(() => {
    if (!open || problems) return;
    fetch('/problem-index.json')
      .then((res) => res.json())
      .then((data: ProblemIndex) => {
        setProblems(
          data.problems.map((p) => ({
            ...p,
            english: p.s.replace(/-/g, ' '),
            numberText: String(p.n),
            chapter: data.chapters[p.c] ?? '',
          }))
        );
      })
      .catch((err) => console.error('Failed to load problem index:', err));
  }, [open, problems]);

  const problemFuse = useMemo(
    () =>
      problems
        ? new Fuse(problems, {
            keys: [
              { name: 't', weight: 0.6 },
              { name: 'english', weight: 0.4 },
            ],
            threshold: 0.35,
            ignoreLocation: true,
            minMatchCharLength: 1,
            isCaseSensitive: false,
          })
        : null,
    [problems]
  );

  // 執行搜尋：文章與題目各取前幾筆；查的是題號時，題目排在前面
  useEffect(() => {
    const q = query.trim();
    if (!q) {
      setResults([]);
      setSelectedIndex(0);
      return;
    }

    const articleItems: ResultItem[] = (fuse ? fuse.search(q) : [])
      .slice(0, MAX_ARTICLES)
      .map((r) => ({ kind: 'article', key: `a-${r.item.id}`, article: r.item }));

    let found: SearchProblem[] = [];
    const num = parseNumberQuery(q);
    if (problems && num) {
      const exact = problems.filter((p) => p.numberText === num);
      const prefix = problems.filter((p) => p.numberText !== num && p.numberText.startsWith(num));
      found = [...exact, ...prefix];
    } else if (problemFuse) {
      found = problemFuse.search(q).map((r) => r.item);
    }
    const problemItems: ResultItem[] = found
      .slice(0, MAX_PROBLEMS)
      .map((p) => ({ kind: 'problem', key: `p-${p.n}`, problem: p }));

    setResults(num ? [...problemItems, ...articleItems] : [...articleItems, ...problemItems]);
    setSelectedIndex(0);
  }, [query, fuse, problems, problemFuse]);

  // Focus input when dialog opens
  useEffect(() => {
    if (open) {
      // 重置查詢
      setQuery('');
      setResults([]);
      setSelectedIndex(0);

      // 延遲對焦確保 Dialog 完全打開
      const timer = setTimeout(() => {
        inputRef.current?.focus();
      }, 200);

      return () => clearTimeout(timer);
    }
  }, [open]);

  const handleNavigate = useCallback((item: ResultItem) => {
    if (item.kind === 'article') {
      router.push(item.article.path);
    } else {
      // 切到題目所在的主題，刷題頁出現後會捲到這一題
      requestProblemFocus(item.problem.i);
      setActiveTab(item.problem.tp);
      if (window.location.pathname !== '/') router.push(`/?tab=${item.problem.tp}`);
    }
    onClose();
  }, [router, onClose, setActiveTab]);

  // 鍵盤導航
  const handleKeyDown = useCallback((e: React.KeyboardEvent) => {
    if (results.length === 0) return;

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setSelectedIndex(prev => Math.min(prev + 1, results.length - 1));
        break;
      case 'ArrowUp':
        e.preventDefault();
        setSelectedIndex(prev => Math.max(prev - 1, 0));
        break;
      case 'Enter':
        e.preventDefault();
        if (results[selectedIndex]) {
          handleNavigate(results[selectedIndex]);
        }
        break;
      case 'Escape':
        e.preventDefault();
        onClose();
        break;
    }
  }, [results, selectedIndex, onClose, handleNavigate]);

  // 滾動選中的項目到可視範圍
  useEffect(() => {
    if (listRef.current) {
      const selectedElement = listRef.current.querySelector(`[data-index="${selectedIndex}"]`) as HTMLElement | null;
      if (selectedElement) {
        selectedElement.scrollIntoView({
          behavior: 'smooth',
          block: 'nearest',
        });
      }
    }
  }, [selectedIndex]);

  const handleClose = () => {
    onClose();
  };


  return (
    <Dialog
      open={open}
      onClose={handleClose}
      fullWidth
      maxWidth="md"
      PaperProps={{
        sx: {
          borderRadius: 2,
          maxHeight: '80vh',
        },
      }}
    >
      <DialogContent sx={{ p: 0 }}>
        {/* 搜尋輸入框 */}
        <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
          <TextField
            inputRef={inputRef}
            fullWidth
            placeholder="搜尋文章或題目：標題、標籤、題號、英文題名…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            slotProps={{
              input: {
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon color="action" />
                  </InputAdornment>
                ),
                endAdornment: query && (
                  <InputAdornment position="end">
                    <IconButton
                      size="small"
                      onClick={() => setQuery('')}
                      edge="end"
                    >
                      <CloseIcon fontSize="small" />
                    </IconButton>
                  </InputAdornment>
                ),
              },
            }}
            variant="outlined"
            sx={{
              '& .MuiOutlinedInput-root': {
                '& fieldset': {
                  borderColor: 'transparent',
                },
                '&:hover fieldset': {
                  borderColor: 'divider',
                },
                '&.Mui-focused fieldset': {
                  borderColor: 'primary.main',
                  borderWidth: 1,
                },
              },
            }}
          />
        </Box>

        {/* 搜尋結果 */}
        <Box
          sx={{
            maxHeight: 'calc(80vh - 100px)',
            overflow: 'auto',
          }}
        >
          {query && results.length === 0 && (
            <Box sx={{ p: 4, textAlign: 'center' }}>
              <Typography color="text.secondary">
                找不到相關的文章或題目
              </Typography>
              <Typography variant="caption" color="text.secondary">
                試試其他關鍵字
              </Typography>
            </Box>
          )}

          {!query && (
            <Box sx={{ p: 4, textAlign: 'center' }}>
              <SearchIcon sx={{ fontSize: 48, color: 'text.disabled', mb: 2 }} />
              <Typography color="text.secondary">
                輸入關鍵字搜尋文章與題目
              </Typography>
              <Typography variant="caption" color="text.secondary">
                文章：標題、標籤、描述　題目：題號（例如 76）、中文或英文題名
              </Typography>
            </Box>
          )}

          {results.length > 0 && (
            <List ref={listRef} sx={{ p: 0 }}>
              {results.map((item, index) => {
                const selected = index === selectedIndex;
                const startsGroup = index === 0 || results[index - 1].kind !== item.kind;
                const groupCount = results.filter((r) => r.kind === item.kind).length;
                return (
                  <React.Fragment key={item.key}>
                    {startsGroup && (
                      <ListSubheader
                        disableSticky
                        sx={{ lineHeight: '32px', fontSize: '0.75rem', color: 'text.secondary', bgcolor: 'background.paper' }}
                      >
                        {item.kind === 'article' ? '文章' : '題目'}（{groupCount}）
                      </ListSubheader>
                    )}
                    <ListItem
                      data-index={index}
                      disablePadding
                      secondaryAction={
                        item.kind === 'problem' ? (
                          <Tooltip title="在 LeetCode 開啟">
                            <IconButton
                              edge="end"
                              size="small"
                              component="a"
                              href={`https://leetcode.com/problems/${item.problem.s}/`}
                              target="_blank"
                              rel="noopener noreferrer"
                              aria-label={`在 LeetCode 開啟 ${item.problem.n}. ${item.problem.t}`}
                              onClick={(e: React.MouseEvent) => e.stopPropagation()}
                            >
                              <OpenIcon fontSize="small" />
                            </IconButton>
                          </Tooltip>
                        ) : undefined
                      }
                      sx={{
                        borderLeft: 3,
                        borderColor: selected ? 'primary.main' : 'transparent',
                        backgroundColor: selected ? 'action.hover' : 'transparent',
                      }}
                    >
                      <ListItemButton onClick={() => handleNavigate(item)} sx={{ py: 1.5, px: 3 }}>
                        {item.kind === 'article' ? (
                          <ArticleRow article={item.article} selected={selected} />
                        ) : (
                          <ProblemRow problem={item.problem} selected={selected} />
                        )}
                      </ListItemButton>
                    </ListItem>
                  </React.Fragment>
                );
              })}
            </List>
          )}
        </Box>

        {/* 提示 */}
        {!isMobile && (
          <Paper
            elevation={0}
            sx={{
              p: 1.5,
              borderTop: 1,
              borderColor: 'divider',
              backgroundColor: 'background.default',
            }}
          >
            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center' }}>
              <Typography variant="caption" color="text.secondary">
                <kbd>↑↓</kbd> 選擇
              </Typography>
              <Typography variant="caption" color="text.secondary">
                <kbd>Enter</kbd> 開啟
              </Typography>
              <Typography variant="caption" color="text.secondary">
                <kbd>Esc</kbd> 關閉
              </Typography>
            </Box>
          </Paper>
        )}
      </DialogContent>
    </Dialog>
  );
};

export default SearchBar;
