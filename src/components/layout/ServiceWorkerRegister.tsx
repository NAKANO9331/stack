"use client";

import { useEffect } from 'react';

/**
 * 註冊 Service Worker（只在正式版啟用；開發模式下會快取到舊程式碼，干擾熱更新）。
 */
export default function ServiceWorkerRegister() {
  useEffect(() => {
    if (process.env.NODE_ENV !== 'production' || !('serviceWorker' in navigator)) return;
    const register = () => {
      navigator.serviceWorker.register('/sw.js').catch((error) => {
        console.error('Service worker registration failed:', error);
      });
    };
    // 等頁面載入完再註冊，不跟首屏搶頻寬
    if (document.readyState === 'complete') register();
    else window.addEventListener('load', register, { once: true });
  }, []);

  return null;
}
