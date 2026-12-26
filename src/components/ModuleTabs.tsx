"use client";

import React from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { Tabs, Tab } from '@mui/material';
import { modules, resolveModule, type ModuleId } from '../lib/modules';
import { useLayout } from '../contexts/LayoutContext';

/**
 * 頂欄的模組分頁：今日／學習／刷題／進度。
 * 每個分頁回到該模組上次停留的地方（刷題記得上次的主題，進度記得上次的子分頁）。
 */
export default function ModuleTabs({ scrollable = false }: { scrollable?: boolean }) {
  const router = useRouter();
  const pathname = usePathname();
  const { activeTab, setActiveTab, practiceTab, progressView } = useLayout();
  const current = resolveModule(pathname, activeTab);

  const go = (id: ModuleId) => {
    if (id === 'today') return router.push('/today');
    // 已經在學習模組裡（課程或文章）就不動，否則進課程
    if (id === 'learn') return current === 'learn' ? undefined : router.push('/patterns');
    // 刷題與進度共用網址 `/`，用 activeTab 區分
    if (pathname !== '/') router.push('/');
    setActiveTab(id === 'practice' ? practiceTab : progressView);
  };

  return (
    <Tabs
      value={current ?? false}
      onChange={(_e, id: ModuleId) => go(id)}
      variant={scrollable ? 'scrollable' : 'standard'}
      scrollButtons={false}
      aria-label="模組"
      sx={{
        minHeight: 40,
        '& .MuiTabs-indicator': { height: 2, borderRadius: 2 },
        '& .MuiTab-root': { minHeight: 40, minWidth: 0, px: 1.75, fontWeight: 500, fontSize: '0.95rem' },
        '& .MuiTab-root.Mui-selected': { fontWeight: 600 },
      }}
    >
      {modules.map((m) => (
        <Tab key={m.id} value={m.id} label={m.label} disableRipple />
      ))}
    </Tabs>
  );
}
