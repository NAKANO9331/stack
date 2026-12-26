"use client";

import React, { useState, useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import {
  AppBar,
  Toolbar,
  Typography,
  Box,
  IconButton,
  Chip,
  useMediaQuery,
  useTheme,
  alpha,
} from '@mui/material';
import {
  Menu as MenuIcon,
  CloudSync,
  Search as SearchIcon,
} from '@mui/icons-material';
import SearchBar from './SearchBar';
import SphereMark from '@/components/brand/SphereMark';
import ModuleTabs from './ModuleTabs';
import UserMenu from './UserMenu';

interface HeaderProps {
  onMenuClick?: () => void;
  isSyncing?: boolean;
  onNavigate?: (tab: string) => void;
  /** 目前的模組有沒有次級側邊欄（手機才需要選單按鈕） */
  showMenu?: boolean;
}

const Header: React.FC<HeaderProps> = ({
  onMenuClick,
  isSyncing = false,
  onNavigate,
  showMenu = true,
}) => {
  const theme = useTheme();
  const matchesMobile = useMediaQuery(theme.breakpoints.down('md'), {
    noSsr: true,
  });
  const router = useRouter();
  const pathname = usePathname();
  const [searchOpen, setSearchOpen] = useState(false);
  const [mounted, setMounted] = useState(false);
  // 掛載前沿用伺服器的桌面版輸出，避免手機上 hydration 不一致（React #418）
  const isMobile = mounted && matchesMobile;

  // 確保客戶端已掛載
  useEffect(() => {
    setMounted(true);
  }, []);

  const handleLogoClick = () => {
    // Navigate to home page if not already there
    if (pathname !== '/') {
      router.push('/');
    }
    // Set activeTab to 'home'，並清掉網址上的 ?tab=
    onNavigate?.('home');
    if (pathname === '/') window.history.replaceState(null, '', '/');
  };

  // 快捷鍵：Cmd/Ctrl + K 打開搜尋
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        setSearchOpen(true);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  return (
    <AppBar position="sticky" elevation={0}>
      <Toolbar>
        {isMobile && showMenu && onMenuClick && (
          <IconButton
            color="inherit"
            edge="start"
            onClick={onMenuClick}
            sx={{ mr: 2 }}
          >
            <MenuIcon />
          </IconButton>
        )}

        {/* Logo/Title */}
        <Box sx={{ display: 'flex', alignItems: 'center', flexGrow: 1, gap: 1.5 }}>
          <IconButton
            onClick={handleLogoClick}
            aria-label="回到首頁"
            sx={{ p: 0.75, '&:hover': { bgcolor: 'rgba(0, 0, 0, 0.05)' } }}
          >
            <SphereMark size={36} />
          </IconButton>

          {/* 模組分頁（桌面） */}
          {!isMobile && (
            <Box sx={{ ml: 1 }}>
              <ModuleTabs />
            </Box>
          )}

          {/* Syncing Indicator */}
          {isSyncing && (
            <Chip
              icon={<CloudSync />}
              label="同步中"
              size="small"
              color="success"
              sx={{
                ml: 2,
                animation: 'pulse 2s infinite',
                '@keyframes pulse': {
                  '0%, 100%': { opacity: 1 },
                  '50%': { opacity: 0.5 },
                },
              }}
            />
          )}
        </Box>

        {/* Search Bar - Only render after mount to avoid hydration mismatch */}
        {mounted && !isMobile && (
          <Box
            onClick={() => setSearchOpen(true)}
            sx={{
              display: 'flex',
              alignItems: 'center',
              backgroundColor: alpha(theme.palette.common.black, 0.05),
              borderRadius: 980,
              px: 2,
              py: 0.75,
              mr: 2,
              cursor: 'pointer',
              minWidth: 200,
              transition: 'all 0.2s',
              '&:hover': {
                backgroundColor: alpha(theme.palette.common.black, 0.08),
              },
            }}
          >
            <SearchIcon sx={{ color: 'text.secondary', mr: 1, fontSize: 20 }} />
            <Typography
              variant="body2"
              sx={{
                color: 'text.secondary',
                flexGrow: 1,
              }}
            >
              搜尋
            </Typography>
            <Chip
              label="⌘K"
              size="small"
              sx={{
                height: 20,
                fontSize: '0.7rem',
                backgroundColor: 'transparent',
                color: 'text.secondary',
              }}
            />
          </Box>
        )}

        {/* Mobile Search Icon - Only render after mount */}
        {mounted && isMobile && (
          <IconButton
            color="inherit"
            onClick={() => setSearchOpen(true)}
            sx={{ mr: 1 }}
          >
            <SearchIcon />
          </IconButton>
        )}

        {/* LeetCode Link */}
        <IconButton
          component="a"
          href="https://leetcode.com/problemset/"
          target="_blank"
          rel="noopener noreferrer"
          sx={{
            color: 'inherit',
            '&:hover': {
              backgroundColor: 'rgba(0, 0, 0, 0.05)',
            },
          }}
          title="Go to LeetCode"
        >
          <Box
            component="svg"
            viewBox="0 0 24 24"
            sx={{ width: 24, height: 24, fill: 'currentColor' }}
          >
            <path d="M13.483 0a1.374 1.374 0 0 0-.961.438L7.116 6.226l-3.854 4.126a5.266 5.266 0 0 0-1.209 2.104 5.35 5.35 0 0 0-.125.513 5.527 5.527 0 0 0 .062 2.362 5.83 5.83 0 0 0 .349 1.017 5.938 5.938 0 0 0 1.271 1.818l4.277 4.193.039.038c2.248 2.165 5.852 2.133 8.063-.074l2.396-2.392c.54-.54.54-1.414.003-1.955a1.378 1.378 0 0 0-1.951-.003l-2.396 2.392a3.021 3.021 0 0 1-4.205.038l-.02-.019-4.276-4.193c-.652-.64-.972-1.469-.948-2.263a2.68 2.68 0 0 1 .066-.523 2.545 2.545 0 0 1 .619-1.164L9.13 8.114c1.058-1.134 3.204-1.27 4.43-.278l3.501 2.831c.593.48 1.461.387 1.94-.207a1.384 1.384 0 0 0-.207-1.943l-3.5-2.831c-.8-.647-1.766-1.045-2.774-1.202l2.015-2.158A1.384 1.384 0 0 0 13.483 0zm-2.866 12.815a1.38 1.38 0 0 0-1.38 1.382 1.38 1.38 0 0 0 1.38 1.382H20.79a1.38 1.38 0 0 0 1.38-1.382 1.38 1.38 0 0 0-1.38-1.382z"/>
          </Box>
        </IconButton>

        {/* 帳號 */}
        <UserMenu />
      </Toolbar>

      {/* 模組分頁（手機）：獨立一列，可左右捲動 */}
      {isMobile && (
        <Box sx={{ px: 1 }}>
          <ModuleTabs scrollable />
        </Box>
      )}

      {/* Search Dialog */}
      <SearchBar open={searchOpen} onClose={() => setSearchOpen(false)} />
    </AppBar>
  );
};

export default Header;
