import React from 'react';
import { LOGO_MARKUP } from './logoMarkup';

/**
 * Stack 標誌：一條螺旋線從球的底部繞到頂端，顏色由藍色往上漸變成深灰。
 * 圖形由產生圖示的腳本輸出到 logoMarkup.ts，與 favicon、PWA 圖示同一個造型。
 */
const SphereMark: React.FC<{ size?: number }> = ({ size = 28 }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 64 64"
    aria-hidden
    focusable="false"
    dangerouslySetInnerHTML={{ __html: LOGO_MARKUP }}
  />
);

export default SphereMark;
