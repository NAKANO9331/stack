# 部署

適用於 Vercel 與 Neon 的免費方案。

## 步驟

1. **建立專案**：於 [Vercel](https://vercel.com) 匯入此儲存庫並部署。
2. **連接資料庫**：Storage → Create Database → Neon。`DATABASE_URL` 會自動加入環境變數。
3. **設定 Google OAuth**：於 [Google Cloud Console](https://console.cloud.google.com) 建立網頁應用程式的 OAuth 用戶端，重新導向 URI 為 `https://<網域>/api/auth/callback/google`。
4. **設定環境變數**：於 Settings → Environment Variables 填入下表的值。
5. **重新部署**：環境變數於下次部署時生效。之後推送至 `main` 會自動部署。

## 環境變數

本機開發時，將 `.config/env.example` 複製為根目錄的 `.env.local`。

| 變數 | 必要性 | 說明 |
|---|---|---|
| `NEXTAUTH_URL` | 登入 | 網站網址 |
| `NEXTAUTH_SECRET` | 登入 | 隨機字串，可用 `openssl rand -base64 32` 產生 |
| `DATABASE_URL` | 登入、同步 | PostgreSQL 連線字串 |
| `DATABASE_URL_UNPOOLED` | 選用 | 直連網址，變更資料庫結構時優先使用 |
| `GOOGLE_CLIENT_ID`、`GOOGLE_CLIENT_SECRET` | 登入（擇一） | Google OAuth |
| `GITHUB_CLIENT_ID`、`GITHUB_CLIENT_SECRET` | 登入（擇一） | GitHub OAuth |
| `ADMIN_EMAIL` | 同步 | 管理員帳號，具有同步權限 |
| `CERTIFICATE_EMAILS` | 選用 | 其他具有同步權限的帳號，以逗號分隔 |
| `NEXT_PUBLIC_SITE_URL` | 選用 | 正式網址，用於 sitemap 與分享圖 |
| `NEXT_PUBLIC_GISCUS_*` | 選用 | 文章留言；未設定時不顯示 |

未設定資料庫與 OAuth 時，網站仍可使用，僅停用登入與同步。

## 資料庫結構

部署時由 `scripts/build/db-sync.js` 執行 `prisma db push`。若變更會造成資料遺失，部署將中止。手動執行：

```bash
DATABASE_URL=<連線字串> npx prisma db push
```
