import { createTheme } from '@mui/material/styles';

/*
 * 設計規範：白色為主、留白充足、大標題、淡灰分隔、單一藍色強調色。
 * 與 src/app/globals.css 的 CSS 變數同一組數值。
 */
export const colors = {
  bg: '#ffffff',
  bgSubtle: '#f5f5f7',
  line: '#e5e5ea',
  lineStrong: '#d2d2d7',
  text: '#1d1d1f',
  text2: '#424245',
  text3: '#6e6e73',
  accent: '#0071e3',
  green: '#248a3d',
  orange: '#b25000',
  red: '#d70015',
};

export const fontSans =
  '-apple-system, BlinkMacSystemFont, "SF Pro Text", var(--font-inter), "PingFang TC", "Noto Sans TC", "Microsoft JhengHei", "Segoe UI", sans-serif';
export const fontMono = '"SF Mono", ui-monospace, Menlo, Consolas, monospace';

/** 數字對齊用（進度、題號），維持無襯線字體 */
export const numeric = { fontVariantNumeric: 'tabular-nums' } as const;

export const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: colors.accent,
      light: '#2997ff',
      dark: '#0058b0',
      contrastText: '#ffffff',
    },
    secondary: { main: colors.text3 },
    background: {
      default: colors.bg,
      paper: colors.bg,
    },
    text: {
      primary: colors.text,
      secondary: colors.text3,
    },
    error: { main: colors.red },
    warning: { main: colors.orange },
    success: { main: colors.green },
    info: { main: colors.accent },
    divider: colors.line,
    action: {
      hover: 'rgba(0, 0, 0, 0.04)',
      selected: 'rgba(0, 113, 227, 0.08)',
    },
  },
  typography: {
    fontFamily: fontSans,
    h1: { fontSize: '2.5rem', fontWeight: 700, letterSpacing: '-0.025em' },
    h2: { fontSize: '1.75rem', fontWeight: 700, letterSpacing: '-0.02em' },
    h3: { fontSize: '1.25rem', fontWeight: 600, letterSpacing: '-0.01em' },
    h4: { fontWeight: 700, letterSpacing: '-0.025em' },
    h5: { fontWeight: 600, letterSpacing: '-0.015em' },
    h6: { fontWeight: 600, letterSpacing: '-0.01em' },
    overline: { fontWeight: 600, letterSpacing: '0.04em', textTransform: 'none' },
    button: { textTransform: 'none', fontWeight: 500 },
  },
  shape: {
    borderRadius: 8,
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        'html, body': { backgroundColor: colors.bg },
      },
    },
    MuiPaper: {
      defaultProps: { elevation: 0 },
      styleOverrides: {
        root: { backgroundImage: 'none', border: `1px solid ${colors.line}` },
      },
    },
    MuiCard: {
      styleOverrides: { root: { border: `1px solid ${colors.line}` } },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: { backgroundColor: colors.bgSubtle, borderRight: `1px solid ${colors.line}` },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        root: {
          color: colors.text,
          backgroundColor: 'rgba(255, 255, 255, 0.8)',
          backdropFilter: 'saturate(180%) blur(20px)',
          border: 'none',
          borderBottom: `1px solid ${colors.line}`,
          boxShadow: 'none',
        },
      },
    },
    MuiButton: {
      defaultProps: { disableElevation: true },
      styleOverrides: {
        root: { borderRadius: 980, paddingInline: 18 },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: { fontWeight: 500, borderRadius: 980 },
        sizeSmall: { height: 24, fontSize: '0.75rem' },
      },
    },
    MuiLinearProgress: {
      styleOverrides: {
        root: { height: 6, borderRadius: 980, backgroundColor: colors.line },
        bar: { borderRadius: 980 },
      },
    },
    MuiTooltip: {
      styleOverrides: {
        tooltip: {
          backgroundColor: 'rgba(29, 29, 31, 0.92)',
          fontSize: '0.78rem',
          borderRadius: 8,
        },
        arrow: { color: 'rgba(29, 29, 31, 0.92)' },
      },
    },
    MuiDivider: {
      styleOverrides: { root: { borderColor: colors.line } },
    },
    MuiListItemButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          margin: '1px 8px',
          '&.Mui-selected': { backgroundColor: 'rgba(0, 113, 227, 0.08)' },
        },
      },
    },
    MuiToggleButton: {
      styleOverrides: {
        root: {
          textTransform: 'none',
          fontWeight: 500,
          borderColor: colors.line,
          '&.Mui-selected': { color: colors.accent, backgroundColor: 'rgba(0, 113, 227, 0.08)' },
        },
      },
    },
    MuiDialog: {
      styleOverrides: {
        paper: { borderRadius: 18, border: 'none', boxShadow: '0 20px 60px rgba(0, 0, 0, 0.18)' },
      },
    },
    MuiMenu: {
      styleOverrides: {
        paper: { borderRadius: 12, boxShadow: '0 10px 30px rgba(0, 0, 0, 0.12)' },
      },
    },
  },
});
