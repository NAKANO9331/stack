"use client";

import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Box, ButtonBase } from '@mui/material';
import { loadCatalog, useLayout } from '@/contexts/LayoutContext';
import { topics } from '@/data/topics';
import WordSphere from '@/components/brand/WordSphere';
import UserMenu from '@/components/layout/UserMenu';

const srOnly = {
  position: 'absolute',
  width: 1,
  height: 1,
  p: 0,
  m: -1,
  overflow: 'hidden',
  clip: 'rect(0 0 0 0)',
  whiteSpace: 'nowrap',
  border: 0,
  '&:focus-within': {
    // 用鍵盤移到清單時顯示出來
    position: 'absolute',
    top: 16,
    left: 16,
    width: 'auto',
    height: 'auto',
    m: 0,
    p: 1.5,
    clip: 'auto',
    zIndex: 2,
    listStyle: 'none',
    bgcolor: '#fff',
    border: '1px solid #e5e5ea',
    borderRadius: '12px',
    display: 'grid',
    gap: 0.5,
  },
} as const;

/** 點擊後等球體張開再切換頁面（毫秒） */
const ENTER_DELAY = 520;
const HOVER_OPENNESS = 0.24;

interface Entry {
  key: string;
  label: string;
  enter: () => void;
  prefetch?: () => unknown;
}

/**
 * 首頁：畫面中央只有詞彙球體，選單在底部。
 * - 球體上的詞彙對應題庫主題：游標停留時顯示主題與進度，點擊直接進入該主題
 * - 游標停在選單上時球體半展開，移開復原；點擊後球體完全張開並進入該頁
 */
const HomePage: React.FC = () => {
  const router = useRouter();
  const { topicSummaries, currentTopicId, setActiveTab, progressView } = useLayout();
  const [hovered, setHovered] = useState<string | null>(null);
  const [entering, setEntering] = useState<string | null>(null);
  const [hoverTopic, setHoverTopic] = useState<number | null>(null);
  const timer = useRef<number>(0);

  const goTab = (tab: string | number) => {
    setActiveTab(tab);
    window.history.replaceState(null, '', `/?tab=${tab}`);
  };

  // 與頂欄的模組一致
  const entries: Entry[] = [
    {
      key: 'today',
      label: '今日',
      enter: () => router.push('/today'),
      prefetch: () => {
        router.prefetch('/today');
        return loadCatalog();
      },
    },
    {
      key: 'learn',
      label: '學習',
      enter: () => router.push('/patterns'),
      prefetch: () => router.prefetch('/patterns'),
    },
    { key: 'practice', label: '刷題', enter: () => goTab(currentTopicId), prefetch: loadCatalog },
    { key: 'progress', label: '進度', enter: () => goTab(progressView), prefetch: loadCatalog },
  ];

  useEffect(() => () => window.clearTimeout(timer.current), []);

  const enter = (entry: Entry) => {
    if (entering) return;
    setEntering(entry.key);
    timer.current = window.setTimeout(entry.enter, ENTER_DELAY);
  };

  // 點擊球體上的詞彙：張開後進入對應主題
  const enterTopic = (topic: number) => {
    if (entering) return;
    setHoverTopic(null);
    setEntering(`topic-${topic}`);
    timer.current = window.setTimeout(() => goTab(topic), ENTER_DELAY);
  };

  // 游標停在詞彙上時，球體下方顯示主題名稱與進度
  const caption = useMemo(() => {
    if (hoverTopic === null) return null;
    const topic = topics.find((t) => t.id === hoverTopic);
    if (!topic) return null;
    const stats = topicSummaries.find((s) => s.topicId === hoverTopic);
    if (!stats) return null;
    return { name: topic.name, stats };
  }, [hoverTopic, topicSummaries]);
  // 淡出時保留最後一次的文字，避免內容先消失
  const lastCaption = useRef(caption);
  if (caption) lastCaption.current = caption;
  const shownCaption = caption ?? lastCaption.current;

  // 選單底下的滑動指示塊：在項目之間平滑移動
  const itemRefs = useRef<Record<string, HTMLButtonElement | null>>({});
  const [indicator, setIndicator] = useState<{ left: number; width: number } | null>(null);
  const activeKey = entering ?? hovered;
  useLayoutEffect(() => {
    const el = activeKey ? itemRefs.current[activeKey] : null;
    if (el) setIndicator({ left: el.offsetLeft, width: el.offsetWidth });
  }, [activeKey]);

  const openness = entering ? 1 : hovered ? HOVER_OPENNESS : 0;

  return (
    <Box
      component="main"
      sx={{
        position: 'relative',
        height: '100vh',
        display: 'grid',
        placeItems: 'center',
        overflow: 'hidden',
        bgcolor: '#fff',
      }}
    >
      <Box component="h1" sx={srOnly}>
        Stack：LeetCode 刷題進度與演算法學習
      </Box>

      {/* 畫布鋪滿畫面，張開時文字才有空間往外擴散 */}
      <Box sx={{ position: 'absolute', inset: 0 }}>
        <WordSphere openness={openness} onHoverTopic={setHoverTopic} onSelectTopic={enterTopic} />
      </Box>

      {/* 右上角：登入／頭像，位置與進入頁面後的頂欄一致 */}
      <Box
        sx={{
          position: 'absolute',
          top: { xs: 12, md: 16 },
          right: { xs: 16, md: 24 },
          zIndex: 2,
          opacity: entering ? 0 : 1,
          transition: 'opacity .35s ease',
        }}
      >
        <UserMenu />
      </Box>

      {/* 螢幕閱讀器與鍵盤使用者：球體上詞彙對應的主題清單 */}
      <Box component="ul" aria-label="刷題主題" sx={srOnly}>
        {topics.map((topic) => (
          <li key={topic.id}>
            <button type="button" onClick={() => enterTopic(topic.id)}>
              {topic.name}
            </button>
          </li>
        ))}
      </Box>

      {/* 游標停在詞彙上時的主題提示 */}
      <Box
        aria-live="polite"
        sx={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: { xs: 100, md: 124 },
          textAlign: 'center',
          pointerEvents: 'none',
          opacity: caption && !entering ? 1 : 0,
          transform: caption && !entering ? 'none' : 'translateY(4px)',
          transition: 'opacity .25s ease, transform .25s ease',
        }}
      >
        {shownCaption && (
          <>
            <Box sx={{ fontSize: '1.05rem', fontWeight: 600, color: '#1d1d1f', letterSpacing: '-0.01em' }}>
              {shownCaption.name}
            </Box>
            <Box sx={{ fontSize: '0.85rem', color: '#6e6e73', mt: 0.25, fontVariantNumeric: 'tabular-nums' }}>
              已完成 {shownCaption.stats.completed} / {shownCaption.stats.total} 題
            </Box>
          </>
        )}
      </Box>

      {/* 底部選單 */}
      <Box
        component="nav"
        aria-label="主選單"
        onMouseLeave={() => setHovered(null)}
        sx={{
          position: 'absolute',
          left: '50%',
          bottom: { xs: 28, md: 44 },
          transform: 'translateX(-50%)',
          display: 'flex',
          gap: 0.5,
          p: 0.75,
          borderRadius: 980,
          bgcolor: 'rgba(255, 255, 255, 0.72)',
          backdropFilter: 'saturate(180%) blur(20px)',
          border: '1px solid #e5e5ea',
          boxShadow: '0 8px 30px rgba(0, 0, 0, 0.06)',
          opacity: entering ? 0 : 1,
          transition: 'opacity .35s ease',
        }}
      >
        {/* 指示塊 */}
        <Box
          aria-hidden
          sx={{
            position: 'absolute',
            top: 6,
            bottom: 6,
            left: indicator?.left ?? 0,
            width: indicator?.width ?? 0,
            borderRadius: 980,
            bgcolor: '#e8e8ed',
            opacity: activeKey && indicator ? 1 : 0,
            transition:
              'left .35s cubic-bezier(.2, .8, .2, 1), width .35s cubic-bezier(.2, .8, .2, 1), opacity .25s ease',
          }}
        />
        {entries.map((entry) => (
          <ButtonBase
            key={entry.key}
            ref={(el) => {
              itemRefs.current[entry.key] = el;
            }}
            disableRipple
            onMouseEnter={() => {
              setHovered(entry.key);
              entry.prefetch?.();
            }}
            onFocus={() => {
              setHovered(entry.key);
              entry.prefetch?.();
            }}
            onBlur={() => setHovered((h) => (h === entry.key ? null : h))}
            onClick={() => enter(entry)}
            sx={{
              position: 'relative',
              px: { xs: 2.25, md: 3 },
              py: 1.1,
              borderRadius: 980,
              fontSize: { xs: '0.95rem', md: '1rem' },
              fontWeight: 500,
              letterSpacing: '0.04em',
              whiteSpace: 'nowrap',
              flexShrink: 0,
              color: activeKey === entry.key ? '#1d1d1f' : '#6e6e73',
              transition: 'color .25s ease',
              '&.Mui-focusVisible': { outline: '3px solid rgba(0, 113, 227, 0.35)' },
            }}
          >
            {entry.label}
          </ButtonBase>
        ))}
      </Box>
    </Box>
  );
};

export default HomePage;
