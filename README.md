# Stack

[![CI](https://github.com/NAKANO9331/stack/actions/workflows/ci.yml/badge.svg)](https://github.com/NAKANO9331/stack/actions/workflows/ci.yml)

依主題刷 LeetCode、追蹤進度，並用逐步演示的課程與文章理解每個技巧。

**線上版本**：<https://algorithm-learning-two.vercel.app>

## 功能

- **今日**：依間隔複習排出到期的題目，再接著上次的主題出新題，每天固定份量
- **一鍵記錄**：在 LeetCode 寫完回來，選「自己寫出來／看了提示／沒寫出來」，自動安排下次複習；每題可寫一則筆記
- **刷題**：12 個主題、2369 題，可依官方難度與常見題單（Hot 100、LeetCode 75、面試 150、Blind 75、NeetCode 150）篩選
- **課程**：50 堂技巧課，從暴力解推到優化，附可逐步播放的演示與 Python 模板
- **文章**：15 章、115 篇資料結構與演算法說明，附數學式、程式碼與演示
- **進度**：完成率、每日題數、連續天數；登入的授權帳號可跨裝置同步
- **搜尋**：`Ctrl / ⌘ + K` 同時搜尋文章與題目（題號、中英文題名）
- **PWA**：可安裝到桌面或手機主畫面，看過的頁面離線可用

## 技術

Next.js 16（App Router）、React 19、TypeScript（strict）、MUI、PostgreSQL（Neon）＋ Prisma 7、NextAuth、Zod、ts-fsrs、Vitest、Playwright、GitHub Actions、Vercel

## 架構

```mermaid
flowchart LR
  MD[articles/*.md] --> Build[建置時產生靜態頁]
  Bank[題庫 JSON] --> Index[搜尋索引、各主題題數]
  Build --> CDN[Vercel CDN]
  Index --> CDN
  CDN --> UI[瀏覽器]
  UI <--> LS[(localStorage<br/>作答日誌)]
  UI <-->|登入後，只傳變動| API["/api/journal"]
  API <--> DB[(PostgreSQL)]
```

### 設計取捨

- **本地優先**：不登入就能完整使用。進度先寫進瀏覽器，登入後才與雲端對帳，網路中斷不影響打卡。
- **只存作答紀錄，不存狀態**：完成與否、複習日期、連續天數都由紀錄推算。更換複習演算法或更新題庫時，不需要轉換使用者的資料。
- **紀錄只新增、不修改**：取消只是標記作廢，所以合併兩台裝置就是取聯集，與順序和次數無關（以隨機產生的資料驗證交換律、結合律與冪等律），不需要詢問使用者保留哪一邊。
- **複習用 FSRS，但每天限量**：一題常要半小時，逾期再多也只列 3 題，做完可以自己再要。
- **寫題與測試留給 LeetCode**：它有完整測資。Stack 只負責決定做什麼、記住什麼。
- **題庫延後載入**：題庫約 800 KB，首頁只需要每個主題的完成數，因此另外產生一份小檔案，進入刷題頁才下載題庫。
- **內容在伺服器端轉成 HTML**：Markdown、數學式與語法上色都在建置時完成，瀏覽器不需要下載這些套件。
- **日期以使用者時區計算**：臺灣早上 8 點前完成的題目算當天，連續天數才不會中斷。

## 測試

| 指令 | 內容 |
|---|---|
| `npm run test:unit` | 日誌合併、複習排程、今日清單、舊資料轉換、日期、題庫資料完整性 |
| `npm run test:db` | 對真的 PostgreSQL 測試同步、使用者隔離、並行寫入（需要 `TEST_DATABASE_URL`） |
| `npm run test:patterns` | 課程與文章裡的程式碼對照暴力解，以及演示步驟（需要 Python 3） |
| `npm run test:e2e` | 記錄、複習、筆記、篩選、搜尋、SEO 與安全標頭；有 `TEST_DATABASE_URL` 時加測兩台裝置同步（先執行 `npm run build`） |
| `npm run typecheck`、`npm run lint` | 型別與程式碼規範 |

每次 push 到 `main` 與每個 pull request 都會由 GitHub Actions 執行。CI 使用臨時的 PostgreSQL，不會連到正式資料庫。

## 快速開始

需要 Node.js 22.18 以上。

```bash
npm install
npm run dev
```

開啟 <http://localhost:3000>。搜尋索引與文章目錄會自動產生。

### 環境變數

在專案根目錄建立 `.env.local`。只在本機刷題可以只填前兩項，登入與同步會停用。

| 變數 | 用途 |
|---|---|
| `NEXTAUTH_URL` | 網站網址，例如 `http://localhost:3000` |
| `NEXTAUTH_SECRET` | 隨機字串，用來加密 session |
| `NEXT_PUBLIC_SITE_URL` | 正式網址，用於 sitemap 與分享圖；預設為線上版本 |
| `DATABASE_URL` | PostgreSQL 連線字串（雲端同步） |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | Google 登入 |
| `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` | GitHub 登入 |
| `ADMIN_EMAIL` | 管理員帳號 |
| `CERTIFICATE_EMAILS` | 可使用雲端同步的帳號，以逗號分隔 |
| `NEXT_PUBLIC_GISCUS_REPO` 等 | 文章留言（Giscus），未設定時不顯示 |

第一次設定資料庫後執行 `DATABASE_URL=… npx prisma db push`。部署到 Vercel 時會自動執行；如果變更會刪除資料，部署會失敗而不會默默刪除。

## 專案結構

```
articles/            文章（每個資料夾一章，Config.md 為章節設定）
prisma/              資料庫結構
scripts/             產生搜尋索引、演示資料與圖示
src/app/             頁面、API、sitemap、分享圖
src/components/      共用介面元件
src/features/        依功能分組：journal（作答日誌與同步）、review（複習與今日）、practice（記錄與筆記）、catalog（題庫進度）
src/contexts/        分頁、側邊欄與進度狀態
src/data/            題庫、題單、難度、課程
src/hooks/           登入狀態
src/lib/             日期、統計、文章讀取
tests/               unit 與 db（Vitest）、e2e（Playwright）、patterns 與 articles（內容驗證）
```

### 新增文章

在 `articles/<章節>/` 新增 Markdown 檔：

```yaml
---
title: 01-1. 文章標題
order: 1
description: 一句話說明
tags: [基礎]
draft: false
---
```

## 技巧課程

### 介面分工

介面分成四個模組，頂欄用分頁切換；側邊欄只顯示目前模組自己的內容。

| 模組 | 網址 | 做什麼 | 側邊欄 |
|---|---|---|---|
| 學習 | `/patterns`、`/patterns/recognizer`、`/patterns/topic/<主題>`、`/patterns/<課>` | 路線、題型辨識器、主題頁、課程 | 路線、辨識器、各主題與課程 |
| 刷題 | `/`（數字分頁） | 依主題勾選 LeetCode 進度 | 12 個主題與進度條 |
| 文章 | `/articles`、`/articles/<章>/<篇>` | 完整說明 | 文章樹 |
| 進度 | `/`（dashboard、analytics） | 完成狀況總覽與分析 | 沒有；頁面上方用「總覽／分析」切換 |

程式裡的對應：`src/lib/modules.ts` 定義模組並判斷目前所在的模組；`components/ModuleTabs.tsx` 是頂欄分頁；`components/Sidebar.tsx` 只負責側邊欄外框（寬度、收合、手機抽屜），各模組的內容在 `components/nav/`；側邊欄用的精簡課程導覽由 `scripts/gen-pattern-nav.js` 產生到 `src/data/patterns/nav.json`（改了課程或路線後要重新執行，`npm run test:patterns` 會檢查有沒有過期）。

`/patterns` 把「題單、題目、文章」用**技巧**串起來：一個技巧 = 一堂課，題目與程式碼都掛在課程底下；課程再依**學習路線**排好先後順序。目前有「滑動視窗」（4 課）、「雙指標」（3 課）、「前綴和與差分」（3 課）、「二分搜尋」（4 課）、「單調堆疊與單調佇列」（4 課）、「堆」（3 課）、「並查集」（3 課）、「動態規劃」（3 課）、「貪心」（3 課）、「回溯」（3 課）、「網格與圖遍歷」（3 課）、「最短路徑」（3 課）、「鏈結串列與二元樹」（3 課）、「位元運算與數論」（4 課）、「字串基礎」（4 課），共 50 課、529 題。

```
src/data/patterns/
├── path.json             學習路線：階段、節點、先修關係；尚未有課程的節點先連到現有文章
├── sliding-window.json   一個主題 = 一個 JSON：主題設定（欄位、說明文字）＋各技巧
├── binary-search.json    （另有 two-pointers、monotonic-stack、prefix-sum、heap、union-find、dp、greedy、backtracking、graph-search、shortest-path、linked-tree、bit-math、string-basics）
│                         技巧內容：一句話關鍵、觸發訊號、暴力解與瓶頸、題單（題號＋角色＋一句關鍵）
├── recognizer.json       題型辨識器的問答流程（跨主題）
├── nav.json / nav.ts     側邊欄用的精簡導覽（階段 → 主題 → 課程名稱），由 scripts/gen-pattern-nav.js 產生
├── types.ts / index.ts / path.ts   型別、讀取函式、路線輔助函式
└── code/<技巧 id>/       template.py（模板）、lc<題號>.py（例題）、選用的 .cpp
src/lib/patterns/         逐步演示產生器（windowSteps.ts、searchSteps.ts）與模板標記解析（templateMarkers.ts）
src/components/patterns/  課程頁元件與樣式
```

- 題目只存題號，標題、連結、難度從題庫（`allTopicsData.json`）取；完成狀態沿用刷題頁的進度，兩邊同步。
- 題庫裡的章節分段不可靠（例如不定長視窗的題目放在「定長」章），所以題目歸屬以課程 JSON 為準；同一題不能出現在兩個技巧。
- 每個主題在自己的 JSON 裡宣告 `markers`（模板要有的 `# @標記`；`trace` 類主題每課階段不同，改在各技巧上宣告 `markers`）、`deltaColumns`（例題差異表的欄位）、`compareColumns`（技巧對照表的欄位）與 `viz`（演示種類：`window`、`search`，或資料驅動的 `trace`——軌跡由 `scripts/gen_traces.py` 產生到 `traces/`，用 `--check` 確認沒過期）。標記會讓演示時高亮正在執行的行，顯示給使用者時會被拿掉。
- 每個例題要有 `delta`（欄位照 `deltaColumns`）與 `lc<題號>.py`；練習與挑戰題要有一句 `note`。
- 新增主題：加一個課程 JSON、在 `index.ts` 的 `raw` 陣列登記、在 `path.json` 放進路線、補辨識器節點，再執行驗證。

新增或修改課程後執行：

```bash
npm run test:patterns   # 資料與路線檢查 + Python 範例（對照暴力解）+ 演示步驟 + 模板標記
```

Python 範例與演示需要 Python 3；`.mjs` 測試需要 Node 22.18 以上（可直接執行 `.ts`）。進度操作的整合測試：`npx tsx tests/patterns/progress.integration.test.ts`。

## 免費部署（Vercel ＋ Neon）

個人使用完全免費，不需要信用卡。

1. **建立網站**：用 GitHub 帳號登入 <https://vercel.com>，Add New → Project，匯入這個倉庫，專案名稱決定網址，按 Deploy。
2. **資料庫**：Vercel 專案 → Storage → Create Database → Neon（Free）→ Connect。會自動加上 `DATABASE_URL` 等環境變數，之後每次部署會自動建立資料表（`scripts/db-sync.js`）。
3. **Google 登入**：<https://console.cloud.google.com> → API 和服務：
   - OAuth 同意畫面：使用者類型選「外部」，發布狀態保持「測試」，測試使用者加入自己的 Gmail。
   - 憑證 → 建立 OAuth 用戶端 ID → 網頁應用程式，已授權的重新導向 URI 填
     `https://<你的網址>/api/auth/callback/google`。
4. **環境變數**：Vercel 專案 → Settings → Environment Variables，填入 `NEXTAUTH_URL`、`NEXTAUTH_SECRET`、`GOOGLE_CLIENT_ID`、`GOOGLE_CLIENT_SECRET`、`ADMIN_EMAIL`（可整份貼上 `.env` 格式的內容）。
5. **重新部署**：Deployments → 最新一筆 → Redeploy。之後 push 到 `main` 就會自動更新。

裝成 App：用 Chrome／Edge 開網站，點網址列的「安裝」；iPhone 用 Safari 的「分享 → 加入主畫面」。

## 資料來源

- 題號、題名與官方難度來自 [LeetCode](https://leetcode.com)，題名改寫為臺灣用語；本站只提供連結，不收錄題目敘述。
- 題單參考 LeetCode 學習計畫、Blind 75 與 [NeetCode 150](https://neetcode.io)。

LeetCode 為其所有者的商標，本專案與其無關。
