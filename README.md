<h1 align="center">Stack</h1>

<p align="center">LeetCode 練習的排程、記錄與學習平台</p>

<p align="center">
  <a href="https://github.com/NAKANO9331/stack/actions/workflows/ci.yml"><img src="https://github.com/NAKANO9331/stack/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Next.js-16-black" alt="Next.js 16">
  <img src="https://img.shields.io/badge/TypeScript-strict-3178c6" alt="TypeScript strict">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License"></a>
</p>

<p align="center">
  <a href="https://algorithm-learning-two.vercel.app"><b>線上版本</b></a> ·
  <a href="docs/architecture.md">架構</a> ·
  <a href="docs/deployment.md">部署</a> ·
  <a href="docs/content.md">內容維護</a>
</p>

<p align="center"><img src="docs/images/practice.gif" alt="由今日清單記錄結果、撰寫筆記、篩選題庫並檢視分析" width="820"></p>

## 功能

| 模組 | 說明 |
|---|---|
| **今日** | 以 FSRS 間隔重複演算法排定複習，並補充固定數量的新題 |
| **刷題** | 12 個主題、2369 題，支援難度與題單篩選；一次操作即可記錄結果並排定下次複習 |
| **學習** | 50 堂技巧課程與 115 篇文章，附逐步演示與經測試的程式碼 |
| **進度** | 主題與題單完成度、每日題數、連續天數 |
| **同步** | 離線可用，登入後跨裝置自動合併 |
| **公開歷程** | 選擇性啟用的公開頁，以及可嵌入 GitHub README 的進度卡片 |

<p align="center"><img src="docs/images/lesson.gif" alt="單調堆疊的逐步演示，同步標示執行中的程式碼" width="520"></p>

## 架構

```mermaid
flowchart LR
  subgraph Client[瀏覽器]
    UI[React 介面] <--> Journal[(作答日誌)]
  end
  subgraph Server[Next.js on Vercel]
    Static[靜態頁面與索引]
    API["/api/journal"]
    Public["/u/handle"]
  end
  Content[Markdown 與題庫 JSON] -->|建置| Static --> UI
  Journal <-->|增量同步| API <--> DB[(PostgreSQL)]
  DB --> Public
```

- **本地優先**：所有操作先寫入瀏覽器，網路與登入狀態不影響使用。
- **事件日誌**：只儲存不可變的作答紀錄，完成度與複習日期皆由紀錄推算。
- **無衝突合併**：合併為集合聯集，滿足交換律、結合律與冪等律，並以性質測試驗證。
- **靜態優先**：文章、數學式與語法標示於建置時完成，題庫僅在需要時載入。

設計取捨與同步協定見 [docs/architecture.md](docs/architecture.md)。

## 技術

| 層級 | 採用 |
|---|---|
| 前端 | Next.js 16（App Router）、React 19、TypeScript、MUI |
| 後端 | Next.js Route Handlers、NextAuth、Zod |
| 資料 | PostgreSQL（Neon）、Prisma 7 |
| 測試 | Vitest、fast-check、Playwright、GitHub Actions |

## 開發

需要 Node.js 22.18 以上。本機練習不需要資料庫。

```bash
npm install
npm run dev          # http://localhost:3000
```

| 指令 | 內容 |
|---|---|
| `npm test` | 單元測試與內容驗證（需要 Python 3） |
| `npm run test:db` | 資料庫測試（需要 `TEST_DATABASE_URL`） |
| `npm run test:e2e` | 瀏覽器測試（先執行 `npm run build`） |
| `npm run typecheck`、`npm run lint` | 型別與程式碼規範 |

```
src/
├── app/          頁面與 API
├── features/     作答日誌、複習排程、練習、題庫進度、公開歷程
├── components/   介面元件
├── content/      文章
├── data/         題庫、課程與演示資料
└── lib/          共用函式
tests/            單元、資料庫、瀏覽器與內容測試
scripts/          建置、資料產生與檢查
prisma/           資料庫結構
```

## 授權

[MIT](LICENSE)。題目資訊來自 [LeetCode](https://leetcode.com)，本專案僅提供連結，與 LeetCode 無隸屬關係。
