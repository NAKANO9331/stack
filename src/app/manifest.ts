import type { MetadataRoute } from 'next';
import { iconUrl } from '@/lib/icons';

/** PWA 應用程式資訊：讓網站可以「加入主畫面」，以獨立視窗開啟 */
export default function manifest(): MetadataRoute.Manifest {
  return {
    name: 'Stack',
    short_name: 'Stack',
    description: '依主題整理的 LeetCode 刷題進度追蹤，搭配資料結構與演算法文章。',
    lang: 'zh-TW',
    start_url: '/',
    scope: '/',
    display: 'standalone',
    orientation: 'any',
    background_color: '#ffffff',
    id: '/',
    theme_color: '#ffffff',
    categories: ['education', 'productivity'],
    icons: [
      { src: iconUrl('icons/icon-192.png'), sizes: '192x192', type: 'image/png', purpose: 'any' },
      { src: iconUrl('icons/icon-512.png'), sizes: '512x512', type: 'image/png', purpose: 'any' },
      { src: iconUrl('icons/icon-maskable-512.png'), sizes: '512x512', type: 'image/png', purpose: 'maskable' },
    ],
    // 與頂欄的三個模組一致，另外直接進文章
    shortcuts: [
      { name: '學習', url: '/patterns', icons: [{ src: iconUrl('icons/icon-192.png'), sizes: '192x192' }] },
      { name: '刷題', url: '/?tab=1', icons: [{ src: iconUrl('icons/icon-192.png'), sizes: '192x192' }] },
      { name: '文章', url: '/articles', icons: [{ src: iconUrl('icons/icon-192.png'), sizes: '192x192' }] },
      { name: '進度', url: '/?tab=dashboard', icons: [{ src: iconUrl('icons/icon-192.png'), sizes: '192x192' }] },
    ],
  };
}
