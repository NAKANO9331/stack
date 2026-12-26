# 新增文章與課程

## 文章

在 `articles/<章節>/` 新增 Markdown 檔，範本見 `articles/_template.md`；`Config.md` 是章節設定。

```yaml
---
title: 01-1. 文章標題
order: 1
description: 一句話說明
tags: [基礎]
draft: false
---
```

## 課程

一個技巧是一堂課，題目與程式碼都掛在課程底下，再依學習路線排序。

```
src/data/patterns/
├── path.json             學習路線：階段、節點、先修關係
├── <主題>.json           主題設定與各技巧：關鍵、觸發訊號、暴力解與瓶頸、題單
├── recognizer.json       題型辨識器的問答流程
├── nav.json              側邊欄導覽（自動產生）
├── traces/               演示軌跡（自動產生）
└── code/<技巧 id>/       template.py（模板）、lc<題號>.py（例題）、選用的 .cpp
```

規則：

- 題目只存題號，標題、連結與難度從題庫取得；同一題不能出現在兩個技巧。
- 模板用 `# @標記` 標出演示時要亮起的行，主題或技巧要在 `markers` 宣告這些標記。顯示給使用者時會拿掉。
- 例題要有 `delta`（欄位照 `deltaColumns`）與 `lc<題號>.py`；練習與挑戰題要有一句 `note`。
- 新增主題：加一個課程 JSON、在 `index.ts` 的 `raw` 登記、放進 `path.json`、補上辨識器節點。

## 重新產生與驗證

自動產生的檔案不要手改。

| 修改了什麼 | 執行 |
|---|---|
| 課程或路線 | `node scripts/generate/gen-pattern-nav.js` |
| 課程演示 | `python3 scripts/generate/gen_traces.py` |
| 文章的圖論演示 | `python3 scripts/generate/gen_graph_viz.py` |
| 文章的陣列演示 | `python3 scripts/generate/gen_array_viz.py` |
| 標誌與圖示 | `npm run generate:icons` |

```bash
npm run test:patterns   # 資料檢查、Python 範例對照暴力解、演示步驟（需要 Python 3）
npm run smoke:patterns  # 逐頁檢查，需先啟動網站；可傳入網址
```
