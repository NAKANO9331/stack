"use client";

import React from 'react';
import { Box, ToggleButton, ToggleButtonGroup } from '@mui/material';
import { progressViews, isProgressView } from '../lib/modules';
import { useLayout } from '../contexts/LayoutContext';

/** 進度模組沒有側邊欄，用頁面上方的子分頁切換「總覽／分析」 */
export default function ProgressViews() {
  const { activeTab, setActiveTab } = useLayout();
  return (
    <Box sx={{ px: { xs: 2, md: 4 }, py: 1.25, borderBottom: '1px solid', borderColor: 'divider', backgroundColor: 'background.paper' }}>
      <ToggleButtonGroup
        exclusive
        size="small"
        value={isProgressView(activeTab) ? activeTab : null}
        onChange={(_e, v) => v && setActiveTab(v)}
        aria-label="進度檢視"
      >
        {progressViews.map((v) => (
          <ToggleButton key={v.tab} value={v.tab} sx={{ px: 2.5, borderRadius: 980 }}>
            {v.label}
          </ToggleButton>
        ))}
      </ToggleButtonGroup>
    </Box>
  );
}
