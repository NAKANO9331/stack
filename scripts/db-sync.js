/**
 * 部署時同步資料表結構（prisma/schema.prisma → 資料庫）。
 * 沒有設定資料庫時直接略過，網站仍可部署（只是不能登入與雲端同步）。
 * 若變更會刪除資料，prisma 會拒絕並讓建置失敗，不會默默刪資料。
 */
const { execSync } = require('child_process');

// Neon 的連線池網址不適合做結構變更，有直連網址時優先使用
const url = process.env.DATABASE_URL_UNPOOLED || process.env.DATABASE_URL;

if (!url) {
  console.log('ℹ️  未設定 DATABASE_URL，略過資料庫同步');
  process.exit(0);
}

execSync('npx prisma db push --skip-generate', {
  stdio: 'inherit',
  env: { ...process.env, DATABASE_URL: url },
});
