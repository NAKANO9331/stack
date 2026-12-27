# Stack

[![CI](https://github.com/NAKANO9331/stack/actions/workflows/ci.yml/badge.svg)](https://github.com/NAKANO9331/stack/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

在 LeetCode 寫題，用 Stack 決定**今天做什麼**、記住**哪些該複習**。

**線上版本**：<https://algorithm-learning-two.vercel.app>

![今日頁：到期的複習、新題與今天完成的題目](docs/images/today.png)

## 功能

- **今日**：依間隔複習（FSRS）排出到期的題目，再補上新題，每天固定份量
- **一鍵記錄**：選「自己寫出來／看了提示／沒寫出來」，自動安排下次複習；每題可寫筆記
- **題庫**：12 個主題、2369 題，可依難度與 Hot 100、LeetCode 75 等題單篩選
- **公開歷程**：選擇開啟後有自己的公開頁，並可把進度卡片放在 GitHub 首頁
- **課程與文章**：50 堂技巧課、115 篇文章，附可逐步播放的演示
- **不登入也能用**：進度存在瀏覽器；授權帳號登入後可跨裝置同步
- **PWA**：可安裝到桌面或手機，看過的頁面離線可用

![刷題頁：依主題與小節列出題目和作答結果](docs/images/practice.png)

## 技術

Next.js 16 · React 19 · TypeScript · MUI · PostgreSQL（Neon）· Prisma 7 · NextAuth · Vitest · Playwright · GitHub Actions · Vercel

## 快速開始

需要 Node.js 22.18 以上。

```bash
npm install
npm run dev
```

開啟 <http://localhost:3000>。只在本機刷題不需要資料庫；登入與同步請把 `.env.example` 複製成 `.env.local` 並填寫。

## 測試

```bash
npm test             # 單元測試與課程內容驗證（需要 Python 3）
npm run test:db      # 資料庫測試，需要 TEST_DATABASE_URL
npm run test:e2e     # 瀏覽器測試，先執行 npm run build
```

## 文件

- [架構與設計取捨](docs/architecture.md)
- [部署與環境變數](docs/deployment.md)
- [新增文章與課程](docs/content.md)

## 授權

程式碼採用 [MIT License](LICENSE)。

題號、題名與難度來自 [LeetCode](https://leetcode.com)，題名改寫為臺灣用語，只提供連結、不收錄題目敘述。LeetCode 為其所有者的商標，本專案與其無關。
