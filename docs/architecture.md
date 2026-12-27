# 架構

## 資料模型

系統只儲存兩種使用者資料：

| 資料 | 性質 | 合併規則 |
|---|---|---|
| 作答紀錄 `Attempt` | 僅新增；內容不可修改，取消以 `voided` 標記 | 依 `id` 取聯集，`voided` 取邏輯或 |
| 筆記 `Note` | 每題一則 | 以 `updatedAt` 較晚者為準 |

完成狀態、複習日期與連續天數皆由作答紀錄推算，不另外儲存。更換複習演算法或更新題庫時，不需要遷移使用者資料。

## 設計取捨

| 決策 | 理由 |
|---|---|
| 本地優先 | 操作先寫入瀏覽器，再於背景同步；離線與未登入時仍可使用 |
| 以聯集合併，不提供衝突選擇 | 合併滿足交換律、結合律與冪等律，結果與裝置順序、重送次數無關 |
| 複習採用 FSRS 並限制每日數量 | 單題所需時間長，逾期題目過多時仍維持可完成的份量 |
| 程式撰寫與評測保留於 LeetCode | 避免重複建置沙箱與測試資料，專注於排程與記錄 |
| 題庫延後載入 | 題庫約 800 KB；首頁僅需各主題的題號清單 |
| 內容於建置時轉換 | 瀏覽器不需載入 Markdown、數學式與語法標示的函式庫 |
| 日期依使用者時區計算 | 避免跨日時連續天數與每日題數錯誤 |

## 同步協定

```mermaid
sequenceDiagram
  participant A as 裝置 A
  participant S as /api/journal
  participant D as PostgreSQL
  participant B as 裝置 B
  A->>A: 寫入 localStorage 與待送佇列
  A->>S: 待送紀錄與 cursor
  S->>S: 驗證 session 與權限
  S->>D: 新增紀錄（略過已存在者）、更新 voided
  D-->>S: cursor 之後的變動
  S-->>A: 變動與新的 cursor
  A->>A: 合併並清除已送達項目
  B->>S: 取得焦點或恢復連線時執行相同流程
```

- **觸發時機**：登入後、停止操作 1.5 秒後、恢復連線、分頁重新取得焦點且距上次同步超過 1 分鐘。
- **失敗處理**：紀錄保留於待送佇列。每筆紀錄具有固定 `id`，重送不會產生重複資料。
- **並行寫入**：伺服器回傳變動時向前重疊 2 分鐘，涵蓋較早開始但較晚完成的請求。
- **帳號隔離**：切換帳號時，本機資料依帳號分開保存。
- **舊版相容**：舊版進度於首次使用時轉換為 `id` 為 `import:<題目 id>` 的紀錄，原始資料保留且唯讀。

## 公開歷程

| 路徑 | 內容 |
|---|---|
| `/u/<handle>` | 完成題數、複習次數、每日題數、主題進度、最近完成的題目 |
| `/u/<handle>/card.svg` | 可嵌入 README 的進度卡片 |

- 預設停用。`PublicProfile` 存在資料列時才公開，停止公開即刪除該列。
- 僅輸出彙整結果。查詢時即排除沒寫出來的紀錄；筆記、信箱與作答結果類別不會輸出。
- 卡片於 CDN 快取 10 分鐘；公開頁標記為 `noindex`。

## 目錄結構

| 路徑 | 職責 |
|---|---|
| `src/app/` | 頁面、API、sitemap 與分享圖 |
| `src/features/journal/` | 作答日誌、儲存、同步協定 |
| `src/features/review/` | 複習排程與今日清單 |
| `src/features/practice/` | 結果記錄與筆記 |
| `src/features/catalog/` | 題庫進度計算 |
| `src/features/profile/` | 公開歷程 |
| `src/components/` | `layout`、`practice`、`progress`、`articles`、`patterns`、`brand` |
| `src/content/articles/` | 文章（Markdown） |
| `src/data/` | 題庫、題單、課程與演示資料 |
| `scripts/` | `build` 建置步驟、`generate` 資料產生、`check` 內容檢查 |
| `tests/` | `unit`、`db`、`e2e`、`patterns`、`articles` |
| `.config/` | Prisma 與 ESLint 設定、環境變數範本 |
