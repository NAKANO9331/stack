import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

export default defineConfig([
  ...nextVitals,
  ...nextTs,
  // React Compiler 的新規則：既有的動畫與播放元件尚未改寫，先列為警告，新程式碼應避免
  { rules: { "react-hooks/set-state-in-effect": "warn", "react-hooks/refs": "warn" } },
  // Node 腳本使用 CommonJS
  { files: ["scripts/**/*.js"], rules: { "@typescript-eslint/no-require-imports": "off" } },
  globalIgnores(["node_modules/**", ".next/**", "out/**", "build/**", "next-env.d.ts", "public/**", "playwright-report/**", "test-results/**"]),
]);
