"use client";

import React, { useState, useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { Drawer, Box, useMediaQuery, useTheme, Typography, IconButton } from '@mui/material';
import { ChevronLeft, Close as CloseIcon } from '@mui/icons-material';
import { Topic } from '@/data/topics';
import { TopicProgress } from '@/types';
import { ArticleNode } from '@/lib/articles';
import Link from 'next/link';
import { getModule, learnSection, learnSections, type ModuleId } from '@/lib/modules';
import { useLayout } from '@/contexts/LayoutContext';
import LearnNav from '@/components/layout/nav/LearnNav';
import PracticeNav from '@/components/layout/nav/PracticeNav';
import ArticlesNav from '@/components/layout/nav/ArticlesNav';

interface SidebarProps {
  /** 目前所在的模組；側邊欄只顯示這個模組自己的導覽 */
  moduleId: ModuleId;
  topics: Topic[];
  topicProgress: TopicProgress[];
  activeTab: string | number;
  onTabChange: (tab: string | number) => void;
  articleTree?: ArticleNode[];
}

/**
 * 次級側邊欄的外框：寬度調整、收合、手機抽屜。
 * 內容由各模組自己的導覽元件（components/nav/*）提供，這裡不放任何模組的資料。
 */
const Sidebar: React.FC<SidebarProps> = ({
  moduleId,
  topics,
  topicProgress,
  activeTab,
  onTabChange,
  articleTree = [],
}) => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const { sidebarWidth, setSidebarWidth, sidebarCollapsed, setSidebarCollapsed, mobileDrawerOpen, setMobileDrawerOpen } =
    useLayout();
  const [isResizing, setIsResizing] = useState(false);
  const router = useRouter();
  const pathname = usePathname();
  const def = getModule(moduleId);

  const closeIfMobile = () => {
    if (isMobile) setMobileDrawerOpen(false);
  };

  useEffect(() => {
    if (!isResizing) return;
    const move = (e: MouseEvent) => {
      // 次級側邊欄緊貼視窗左側，滑鼠位置就是寬度
      if (e.clientX >= 200 && e.clientX <= 500) setSidebarWidth(e.clientX);
    };
    const up = () => setIsResizing(false);
    document.addEventListener('mousemove', move);
    document.addEventListener('mouseup', up);
    return () => {
      document.removeEventListener('mousemove', move);
      document.removeEventListener('mouseup', up);
    };
  }, [isResizing, setSidebarWidth]);

  const selectTopic = (id: number) => {
    if (pathname !== '/') router.push('/');
    onTabChange(id);
    closeIfMobile();
  };

  const section = learnSection(pathname);
  const nav =
    moduleId === 'learn' ? (
      section === 'articles' ? (
        <ArticlesNav articleTree={articleTree} onNavigate={closeIfMobile} />
      ) : (
        <LearnNav onNavigate={closeIfMobile} />
      )
    ) : moduleId === 'practice' ? (
      <PracticeNav topics={topics} topicProgress={topicProgress} activeTab={activeTab} onSelect={selectTopic} />
    ) : null;

  // 學習模組：課程／文章切換（分段控制）
  const sectionSwitch = moduleId === 'learn' && (
    <Box
      role="tablist"
      aria-label="學習內容"
      sx={{
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: 0.5,
        mx: 2,
        mt: 1.5,
        mb: 0.5,
        p: 0.5,
        borderRadius: '10px',
        bgcolor: 'rgba(0, 0, 0, 0.05)',
      }}
    >
      {learnSections.map((s) => {
        const active = (section ?? 'course') === s.id;
        return (
          <Box
            key={s.id}
            component={Link}
            href={s.href}
            role="tab"
            aria-selected={active}
            sx={{
              py: 0.6,
              borderRadius: '8px',
              textAlign: 'center',
              fontSize: '0.85rem',
              fontWeight: active ? 600 : 500,
              color: active ? 'text.primary' : 'text.secondary',
              textDecoration: 'none',
              bgcolor: active ? '#fff' : 'transparent',
              boxShadow: active ? '0 1px 3px rgba(0,0,0,0.12)' : 'none',
              transition: 'background-color .2s ease, color .2s ease, box-shadow .2s ease',
              '&:hover': { color: 'text.primary' },
            }}
          >
            {s.label}
          </Box>
        );
      })}
    </Box>
  );

  const drawerContent = (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column', backgroundColor: 'background.paper' }}>
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          px: 2.5,
          py: 1.25,
          borderBottom: '1px solid',
          borderColor: 'divider',
        }}
      >
        <Box sx={{ minWidth: 0 }}>
          <Typography variant="subtitle1" sx={{ fontWeight: 700, lineHeight: 1.3 }}>
            {def.label}
          </Typography>
          <Typography variant="caption" color="text.secondary" noWrap sx={{ display: 'block' }}>
            {def.description}
          </Typography>
        </Box>
        <IconButton
          onClick={() => (isMobile ? setMobileDrawerOpen(false) : setSidebarCollapsed(true))}
          size="small"
          sx={{ color: 'text.secondary' }}
          aria-label={isMobile ? '關閉選單' : '收合側邊欄'}
        >
          {isMobile ? <CloseIcon /> : <ChevronLeft />}
        </IconButton>
      </Box>
      {sectionSwitch}
      <Box sx={{ flexGrow: 1, overflowY: 'auto', overflowX: 'hidden' }}>{nav}</Box>
    </Box>
  );

  if (isMobile) {
    return (
      <Drawer
        variant="temporary"
        anchor="bottom"
        open={mobileDrawerOpen}
        onClose={() => setMobileDrawerOpen(false)}
        ModalProps={{ keepMounted: true }}
        sx={{
          '& .MuiDrawer-paper': {
            height: '80vh',
            maxHeight: '80vh',
            borderTopLeftRadius: 16,
            borderTopRightRadius: 16,
            boxSizing: 'border-box',
          },
        }}
      >
        {drawerContent}
      </Drawer>
    );
  }

  if (sidebarCollapsed) return null;

  return (
    <Box sx={{ display: 'flex', position: 'relative' }}>
      <Drawer
        variant="permanent"
        sx={{
          width: sidebarWidth,
          flexShrink: 0,
          '& .MuiDrawer-paper': {
            width: sidebarWidth,
            boxSizing: 'border-box',
            position: 'relative',
            transition: isResizing ? 'none' : 'width 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          },
        }}
      >
        {drawerContent}
      </Drawer>

      {/* 拖曳調整寬度 */}
      <Box
        onMouseDown={(e) => {
          e.preventDefault();
          setIsResizing(true);
        }}
        sx={{
          width: '8px',
          cursor: 'col-resize',
          position: 'absolute',
          right: -4,
          top: 0,
          bottom: 0,
          zIndex: 1300,
          '&:hover::after, &[data-active="true"]::after': {
            content: '""',
            position: 'absolute',
            left: 2.5,
            width: '3px',
            height: '100%',
            backgroundColor: theme.palette.primary.main,
            opacity: 0.35,
          },
        }}
        data-active={isResizing}
      />
    </Box>
  );
};

export default Sidebar;
