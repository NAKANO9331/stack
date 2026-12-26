import type { NextConfig } from "next";

// 開發模式的熱更新需要 eval；正式環境不開放
const scriptSrc = ["'self'", "'unsafe-inline'", "https://giscus.app", ...(process.env.NODE_ENV === "development" ? ["'unsafe-eval'"] : [])];

/**
 * 靜態頁無法帶每次不同的 nonce，所以行內 script 仍需 'unsafe-inline'；
 * 其餘來源一律限制在本站與實際用到的服務（Giscus 留言、登入頭像）。
 */
const csp = [
  "default-src 'self'",
  `script-src ${scriptSrc.join(" ")}`,
  "style-src 'self' 'unsafe-inline' https://giscus.app",
  "img-src 'self' data: blob: https://*.googleusercontent.com https://avatars.githubusercontent.com",
  "font-src 'self' data:",
  "connect-src 'self'" + (process.env.NODE_ENV === "development" ? " ws:" : ""),
  "frame-src https://giscus.app",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self' https://accounts.google.com https://github.com",
  "frame-ancestors 'none'",
].join("; ");

const nextConfig: NextConfig = {
  poweredByHeader: false,
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "Content-Security-Policy", value: csp },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
        ],
      },
    ];
  },
};

export default nextConfig;
