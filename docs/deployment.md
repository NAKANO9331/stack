# 部署（Vercel ＋ Neon）

個人使用完全免費，不需要信用卡。

1. **建立網站**：用 GitHub 帳號登入 <https://vercel.com>，Add New → Project，匯入這個倉庫，專案名稱決定網址，按 Deploy。
2. **資料庫**：Vercel 專案 → Storage → Create Database → Neon（Free）→ Connect。會自動加上 `DATABASE_URL` 等環境變數，之後每次部署會自動建立資料表（`scripts/build/db-sync.js`）。
3. **Google 登入**：<https://console.cloud.google.com> → API 和服務：
   - OAuth 同意畫面：使用者類型選「外部」，發布狀態保持「測試」，測試使用者加入自己的 Gmail。
   - 憑證 → 建立 OAuth 用戶端 ID → 網頁應用程式，已授權的重新導向 URI 填
     `https://<你的網址>/api/auth/callback/google`。
4. **環境變數**：Vercel 專案 → Settings → Environment Variables，填入 `NEXTAUTH_URL`、`NEXTAUTH_SECRET`、`GOOGLE_CLIENT_ID`、`GOOGLE_CLIENT_SECRET`、`ADMIN_EMAIL`（可整份貼上 `.env` 格式的內容）。
5. **重新部署**：Deployments → 最新一筆 → Redeploy。之後 push 到 `main` 就會自動更新。

裝成 App：用 Chrome／Edge 開網站，點網址列的「安裝」；iPhone 用 Safari 的「分享 → 加入主畫面」。

## 環境變數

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

## 資料庫結構

部署時會自動執行 `prisma db push`。如果變更會刪除資料，部署會失敗，不會默默刪除。本機第一次設定時執行 `DATABASE_URL=… npx prisma db push`。
