# 內容維護

## 文章

文章位於 `src/content/articles/<章節>/`，範本為 `src/content/articles/_template.md`，章節名稱與說明設定於各章的 `Config.md`。

```yaml
---
title: 08-3. 拓撲排序
order: 3
description: 一句完整的內容摘要
tags: [graph, DAG]
draft: false
---
```

### 撰寫規範

- 標題直接描述主題，不使用問句或比喻。
- 依序包含：問題定義、原理、實作、正確性或前提、例題、複雜度、常見錯誤。
- 複雜度以「項目、時間、空間」表格呈現，並註明平均、均攤或最壞情況。
- 程式碼必須可執行，並由 `tests/articles/` 與暴力解對照驗證。
- 術語依下表統一，由 `tests/unit/articles.test.ts` 檢查。

| 使用 | 不使用 |
|---|---|
| 列舉、最佳化、走訪 | 枚舉、優化、遍歷 |
| 堆積、最小堆積、最大堆積 | 堆、小根堆、大根堆 |
| 最長共同子序列、最近共同祖先 | 最長公共子序列、最近公共祖先 |
| 最佳子結構、排容原理 | 最優子結構、容斥原理 |
| 子集合、連通分量、索引 | 子集、連通塊、下標 |
| 對照測試 | 對拍 |

## 課程

```
src/data/patterns/
├── path.json           學習路線與先修關係
├── <主題>.json         技巧說明、適用訊號、暴力解與最佳化、題單
├── recognizer.json     題型辨識流程
├── nav.json            導覽資料（自動產生）
├── traces/             演示軌跡（自動產生）
└── code/<技巧>/        template.py、lc<題號>.py 與選用的 .cpp
```

- 題目僅記錄題號，標題、連結與難度由題庫提供；同一題不得重複出現在不同技巧。
- 模板以 `# @標記` 指定演示時標示的程式行，標記須於 `markers` 宣告。
- 例題需提供 `delta` 與對應的程式碼；練習題與挑戰題需提供 `note`。

## 產生與驗證

自動產生的檔案不應手動修改。

| 變更內容 | 執行 |
|---|---|
| 課程或學習路線 | `node scripts/generate/gen-pattern-nav.js` |
| 課程演示 | `python3 scripts/generate/gen_traces.py` |
| 文章的圖論演示 | `python3 scripts/generate/gen_graph_viz.py` |
| 文章的陣列演示 | `python3 scripts/generate/gen_array_viz.py` |
| 圖示 | `npm run generate:icons` |

```bash
npm run test:content   # 資料一致性、程式碼對照測試與演示步驟
npm run test:pages     # 逐頁檢查，需先啟動網站
```
