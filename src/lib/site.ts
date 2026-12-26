/** 網站的正式網址；換網域時設定 NEXT_PUBLIC_SITE_URL 即可 */
export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL ?? 'https://algorithm-learning-two.vercel.app').replace(/\/$/, '');

export const SITE_DESCRIPTION = '依主題整理的 LeetCode 刷題進度追蹤，搭配資料結構與演算法文章。';
