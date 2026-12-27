# 架構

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

## 設計取捨

- **本地優先**：不登入就能完整使用。進度先寫進瀏覽器，登入後才與雲端對帳，網路中斷不影響打卡。
- **只存作答紀錄，不存狀態**：完成與否、複習日期、連續天數都由紀錄推算。更換複習演算法或更新題庫時，不需要轉換使用者的資料。
- **紀錄只新增、不修改**：取消只是標記作廢，所以合併兩台裝置就是取聯集，與順序和次數無關（以隨機產生的資料驗證交換律、結合律與冪等律），不需要詢問使用者保留哪一邊。
- **複習用 FSRS，但每天限量**：一題常要半小時，逾期再多也只列 3 題，做完可以自己再要。
- **寫題與測試留給 LeetCode**：它有完整測資。Stack 只負責決定做什麼、記住什麼。
- **題庫延後載入**：題庫約 800 KB，首頁只需要每個主題的完成數，因此另外產生一份小檔案，進入刷題頁才下載題庫。
- **內容在伺服器端轉成 HTML**：Markdown、數學式與語法上色都在建置時完成，瀏覽器不需要下載這些套件。
- **日期以使用者時區計算**：臺灣早上 8 點前完成的題目算當天，連續天數才不會中斷。

## 登入與雲端同步

```mermaid
sequenceDiagram
  participant A as 裝置 A
  participant S as /api/journal
  participant D as PostgreSQL
  participant B as 裝置 B
  A->>A: 記錄作答，寫入 localStorage 與待送清單
  A->>S: 待送的紀錄 ＋ 上次的位置（cursor）
  S->>S: 檢查 session 與同步權限
  S->>D: 新增沒有的紀錄；作廢只會由否變成是
  D-->>S: cursor 之後的所有變動
  S-->>A: 變動 ＋ 新的 cursor
  A->>A: 取聯集，清除已送達的項目
  B->>S: 切回分頁或恢復連線時，同樣的流程
```

- **何時同步**：登入後、操作停止 1.5 秒後、恢復連線、切回分頁且距離上次超過 1 分鐘。
- **失敗時**：紀錄留在待送清單，下次再送。重送不會重複，因為每筆紀錄有固定的 id。
- **避免漏資料**：伺服器取回變動時往前多看 2 分鐘，涵蓋同時寫入但較晚完成的請求。
- **換帳號**：前一個帳號的資料先收起來，不會混進新帳號；換回來時還在。
- **舊版資料**：本機與雲端的舊進度在第一次使用時轉成作答紀錄（id 為 `import:<題目 id>`，多台裝置各自轉換也只有一筆）。舊資料只讀不刪。

相關程式：`src/features/journal/`；測試：`tests/unit/journal*.test.ts`、`tests/db/`、`tests/e2e/sync.spec.ts`。

## 公開歷程

`/u/<名稱>` 是公開頁，`/u/<名稱>/card.svg` 是放在 GitHub README 的卡片，從帳號選單開啟。

- **預設不公開**：`PublicProfile` 有資料列才公開，停止公開時直接刪除。
- **只輸出彙整結果**：完成與複習次數、每日題數、主題進度、最近完成的題目。筆記、信箱、看了提示與沒寫出來的紀錄都不會輸出；沒寫出來的在查詢資料庫時就排除。
- **日期**：伺服器在 UTC，所以開啟時記下使用者的時區，用來計算日期與連續天數。
- **快取**：卡片在 CDN 保留 10 分鐘；GitHub 另有自己的圖片快取。公開頁不讓搜尋引擎收錄。

## 程式碼位置

| 路徑 | 內容 |
|---|---|
| `src/app/` | 頁面、API、sitemap、分享圖 |
| `src/features/` | 依功能分組：`journal` 作答日誌與同步、`review` 複習與今日、`practice` 記錄與筆記、`catalog` 題庫進度、`profile` 公開歷程 |
| `src/components/` | 介面元件：`layout` 外框與導覽、`practice` 刷題、`progress` 進度、`articles` 文章、`patterns` 課程、`brand` 標誌 |
| `src/contexts/`、`src/hooks/` | 分頁與側邊欄狀態、登入狀態 |
| `src/data/` | 題庫、題單、難度、課程與演示資料 |
| `src/lib/` | 日期、統計、文章讀取等共用函式 |
| `scripts/` | `build` 建置時執行、`generate` 產生圖示與演示資料、`check` 內容驗證 |
| `tests/` | `unit` 與 `db`（Vitest）、`e2e`（Playwright）、`patterns` 與 `articles`（內容驗證） |
| `.config/prisma.ts` | Prisma 設定，CLI 會自動讀取 |
