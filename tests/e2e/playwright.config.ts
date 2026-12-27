import path from 'node:path';
import { defineConfig, devices } from '@playwright/test';

const PORT = 3100;
const root = path.resolve(__dirname, '../..');

export default defineConfig({
  testDir: '.',
  outputDir: path.join(root, 'test-results'),
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [['github'], ['html', { open: 'never', outputFolder: path.join(root, 'playwright-report') }]] : 'list',
  use: {
    baseURL: `http://localhost:${PORT}`,
    locale: 'zh-TW',
    timezoneId: 'Asia/Taipei',
    // Service Worker 會攔截請求，讓測試無法模擬 API
    serviceWorkers: 'block',
    trace: 'on-first-retry',
    // 可指定已安裝的 Chromium；未設定時用 npx playwright install 下載的版本
    launchOptions: { executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH || undefined },
  },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile', use: { ...devices['Pixel 7'] }, grep: /@mobile/ },
  ],
  // 測試正式版建置結果，請先執行 npm run build
  webServer: {
    cwd: root,
    command: `npx next start -p ${PORT}`,
    url: `http://localhost:${PORT}/robots.txt`,
    reuseExistingServer: !process.env.CI,
    env: {
      NEXTAUTH_URL: `http://localhost:${PORT}`,
      NEXTAUTH_SECRET: 'e2e-only',
      // 有測試資料庫時，同步測試會走真的登入 session 與資料庫；沒有時略過
      DATABASE_URL: process.env.TEST_DATABASE_URL ?? '',
      CERTIFICATE_EMAILS: 'e2e@example.com,e2e-profile@example.com',
    },
  },
});
