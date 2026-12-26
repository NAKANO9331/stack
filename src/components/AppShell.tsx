"use client";

import React, { useState } from 'react';
import { Box, Fab } from '@mui/material';
import { Menu as MenuIcon } from '@mui/icons-material';
import { usePathname } from 'next/navigation';
import { useLayout } from '../contexts/LayoutContext';
import { useProgressSync } from '../hooks/useProgressSync';
import { getModule, resolveModule } from '../lib/modules';
import Sidebar from './Sidebar';
import Header from './Header';
import ProgressViews from './ProgressViews';
import SyncConflictModal from './SyncConflictModal';
import { topics } from '../data/topics';

interface AppShellProps {
  children: React.ReactNode;
}

/**
 * 整個 App 的外殼，分三層：
 *   頂欄（Header）   品牌、模組分頁、搜尋、帳號
 *   次級導覽（Sidebar）  只顯示目前模組自己的內容；沒有側邊欄的模組改用頁面上方的子分頁
 *   內容（main）      各模組的頁面
 */
const AppShell: React.FC<AppShellProps> = ({ children }) => {
  const {
    activeTab,
    setActiveTab,
    sidebarCollapsed,
    setSidebarCollapsed,
    setMobileDrawerOpen,
    topicProgress,
    setTopicProgress,
    articleTree,
    isClient,
    progressReady,
  } = useLayout();

  const { isSyncing, conflicts, resolveConflicts } = useProgressSync(
    topicProgress,
    setTopicProgress,
    progressReady
  );
  // 「稍後決定」只隱藏目前這批衝突；未解決前這些主題不會上傳
  const [dismissed, setDismissed] = useState<typeof conflicts | null>(null);
  const cloudUpdatedAt = conflicts.reduce<string | null>(
    (latest, c) =>
      c.cloudUpdatedAt && (!latest || c.cloudUpdatedAt > latest) ? c.cloudUpdatedAt : latest,
    null
  );

  // 首頁只顯示球體，不顯示頂欄與側邊欄
  const pathname = usePathname();
  const immersive = pathname === '/' && activeTab === 'home';
  const moduleId = resolveModule(pathname, activeTab);
  const hasSidebar = !!moduleId && getModule(moduleId).sidebar;

  const conflictModal = conflicts.length > 0 && conflicts !== dismissed && (
    <SyncConflictModal
      localData={conflicts.map((c) => c.local)}
      cloudData={conflicts.map((c) => c.cloud)}
      cloudUpdatedAt={cloudUpdatedAt}
      onResolve={resolveConflicts}
      onCancel={() => setDismissed(conflicts)}
    />
  );

  if (immersive) {
    return (
      <Box sx={{ height: '100vh' }}>
        {children}
        {conflictModal}
      </Box>
    );
  }

  return (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        // 從首頁進入時整個介面淡入
        animation: 'shell-in .5s ease both',
        '@keyframes shell-in': { from: { opacity: 0 }, to: { opacity: 1 } },
      }}
    >
      <Header
        isSyncing={isSyncing}
        onNavigate={setActiveTab}
        onMenuClick={() => setMobileDrawerOpen(true)}
        showMenu={hasSidebar}
      />

      <Box sx={{ display: 'flex', flex: 1, overflow: 'hidden', position: 'relative' }}>
        {/* 側邊欄收合後，用浮動按鈕叫回來 */}
        {isClient && hasSidebar && (
          <Fab
            color="primary"
            size="small"
            aria-label="展開側邊欄"
            onClick={() => setSidebarCollapsed(false)}
            sx={{
              position: 'fixed',
              left: 16,
              top: 104,
              zIndex: 1400,
              display: sidebarCollapsed ? { xs: 'none', md: 'flex' } : 'none',
            }}
          >
            <MenuIcon />
          </Fab>
        )}

        {isClient && moduleId && hasSidebar && (
          <Sidebar
            moduleId={moduleId}
            topics={topics}
            topicProgress={topicProgress}
            activeTab={activeTab}
            onTabChange={setActiveTab}
            articleTree={articleTree}
          />
        )}

        <Box sx={{ flexGrow: 1, minWidth: 0, display: 'flex', flexDirection: 'column' }}>
          {moduleId === 'progress' && <ProgressViews />}
          <Box
            component="main"
            // 切換頁面或主題時重新播放進場動畫
            key={`${pathname}?${activeTab}`}
            sx={{
              flex: 1,
              minHeight: 0,
              overflow: 'auto',
              backgroundColor: 'background.default',
              animation: 'page-in .45s cubic-bezier(.2, .8, .2, 1) both',
              '@keyframes page-in': {
                from: { opacity: 0, transform: 'translateY(8px)' },
                to: { opacity: 1, transform: 'none' },
              },
            }}
          >
            {children}
          </Box>
        </Box>
      </Box>

      {/* Conflict Resolution Modal */}
      {conflictModal}
    </Box>
  );
};

export default AppShell;
