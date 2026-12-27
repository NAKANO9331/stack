"use client";

import React, { useState } from 'react';
import { Avatar, Box, Chip, IconButton, Menu, MenuItem, Typography } from '@mui/material';
import { AccountCircle } from '@mui/icons-material';
import dynamic from 'next/dynamic';
import { useAuth } from '@/hooks/useAuth';

const PublicProfileDialog = dynamic(() => import('@/features/profile/PublicProfileDialog'), { ssr: false });

/**
 * 帳號按鈕：未登入顯示「登入」，登入後顯示頭像，點開有帳號資訊與登出。
 * 頂欄與首頁共用。
 */
export default function UserMenu() {
  const { user, isAuthenticated, isLoading, canSync, login, logout } = useAuth();
  const [profileOpen, setProfileOpen] = useState(false);
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const close = () => setAnchorEl(null);

  // 載入登入狀態時先佔位，避免按鈕閃一下「登入」又變成頭像
  if (isLoading) return <Box sx={{ width: 32, height: 32 }} aria-hidden />;

  if (!isAuthenticated || !user) {
    return (
      <Chip
        label="登入"
        onClick={login}
        color="primary"
        sx={{ fontWeight: 500, cursor: 'pointer' }}
      />
    );
  }

  return (
    <>
      <IconButton onClick={(e) => setAnchorEl(e.currentTarget)} aria-label="帳號選單" sx={{ p: 0 }}>
        {user.image ? (
          <Avatar src={user.image} alt={user.name || '使用者'} sx={{ width: 32, height: 32 }} />
        ) : (
          <AccountCircle sx={{ fontSize: 32 }} />
        )}
      </IconButton>
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={close}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
        transformOrigin={{ vertical: 'top', horizontal: 'right' }}
        slotProps={{ paper: { sx: { mt: 1.5, minWidth: 200 } } }}
      >
        <MenuItem disabled>
          <Box>
            <Typography variant="body2" color="text.secondary">
              帳號
            </Typography>
            <Typography variant="body1" sx={{ fontWeight: 600 }}>
              {user.name}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {user.email}
            </Typography>
          </Box>
        </MenuItem>
        {canSync && (
          <MenuItem
            onClick={() => {
              setProfileOpen(true);
              close();
            }}
          >
            公開歷程
          </MenuItem>
        )}
        <MenuItem
          onClick={() => {
            logout();
            close();
          }}
        >
          <Typography color="error">登出</Typography>
        </MenuItem>
      </Menu>
      {profileOpen && <PublicProfileDialog onClose={() => setProfileOpen(false)} />}
    </>
  );
}
