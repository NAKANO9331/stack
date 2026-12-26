import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import "./globals.css";
import AuthProvider from "@/components/layout/AuthProvider";
import ThemeRegistry from "@/components/layout/ThemeRegistry";
import { LayoutProvider } from "@/contexts/LayoutContext";
import AppShell from "@/components/layout/AppShell";
import ServiceWorkerRegister from "@/components/layout/ServiceWorkerRegister";
import { iconUrl } from "@/lib/icons";
import { SITE_DESCRIPTION, SITE_URL } from "@/lib/site";

// Apple 裝置使用系統字型（SF Pro / 蘋方），其他平台以 Inter 作為接近的替代
// 字型檔來自 npm 套件，建置時不需要連到 Google
const inter = localFont({
  src: "../../node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
  variable: "--font-inter",
  weight: "100 900",
  display: "swap",
});

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: "Stack",
    template: "%s · Stack",
  },
  applicationName: "Stack",
  description: SITE_DESCRIPTION,
  openGraph: { type: "website", siteName: "Stack", locale: "zh_TW" },
  twitter: { card: "summary_large_image" },
  icons: {
    icon: [
      { url: iconUrl('favicon.svg'), type: 'image/svg+xml' },
      { url: iconUrl('icons/icon-32.png'), sizes: '32x32', type: 'image/png' },
      { url: iconUrl('icons/icon-192.png'), sizes: '192x192', type: 'image/png' },
    ],
    // iPhone 的主畫面圖示必須是 PNG
    apple: iconUrl('icons/apple-touch-icon.png'),
  },
  // iPhone「加入主畫面」後以全螢幕開啟
  appleWebApp: {
    capable: true,
    title: "Stack",
    statusBarStyle: "default",
  },
  keywords: ["LeetCode", "演算法", "資料結構", "刷題", "程式設計", "面試準備"],
};

export const viewport: Viewport = {
  themeColor: "#ffffff",
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-TW">
      <body
        suppressHydrationWarning
        className={`${inter.variable} antialiased`}
      >
        <ThemeRegistry>
          <AuthProvider>
            <LayoutProvider>
              <AppShell>
                {children}
              </AppShell>
            </LayoutProvider>
          </AuthProvider>
        </ThemeRegistry>
        <ServiceWorkerRegister />
      </body>
    </html>
  );
}
