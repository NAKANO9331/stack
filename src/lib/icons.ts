/**
 * 圖示網址加上版本號。換 logo 後把 ICON_VERSION 加一：
 * 網址改變後，瀏覽器與已安裝的 PWA 才會知道圖示換了（同一個網址常被系統沿用舊圖示）。
 */
export const ICON_VERSION = 5;

export const iconUrl = (file: string) => `/${file}?v=${ICON_VERSION}`;
