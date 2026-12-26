import { defineConfig } from 'prisma/config';

// 路徑相對於這個檔案
export default defineConfig({
  schema: '../prisma/schema.prisma',
  datasource: {
    // Neon 的連線池網址不適合做結構變更，有直連網址時優先使用
    url: process.env.DATABASE_URL_UNPOOLED ?? process.env.DATABASE_URL ?? '',
  },
});
