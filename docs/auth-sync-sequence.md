# 登入與雲端同步

```mermaid
sequenceDiagram
  participant A as 裝置 A
  participant S as /api/journal
  participant D as PostgreSQL
  participant B as 裝置 B
  A->>A: 記錄作答，寫入 localStorage 與待送清單
  A->>S: 待送的紀錄 ＋ 上次的位置（cursor）
  S->>S: 檢查 session 與同步權限
  S->>D: 新增沒有的紀錄；作廢只會由否變成是
  D-->>S: cursor 之後的所有變動
  S-->>A: 變動 ＋ 新的 cursor
  A->>A: 取聯集，清除已送達的項目
  B->>S: 切回分頁或恢復連線時，同樣的流程
```

- **何時同步**：登入後、操作停止 1.5 秒後、恢復連線、切回分頁且距離上次超過 1 分鐘。
- **失敗時**：紀錄留在待送清單，下次再送。重送不會重複，因為每筆紀錄有固定的 id。
- **避免漏資料**：伺服器取回變動時往前多看 2 分鐘，涵蓋同時寫入但較晚完成的請求。
- **換帳號**：前一個帳號的資料先收起來，不會混進新帳號；換回來時還在。
- **舊版資料**：本機與雲端的舊進度在第一次使用時轉成作答紀錄（id 為 `import:<題目 id>`，多台裝置各自轉換也只有一筆）。舊資料只讀不刪。

相關程式：`src/features/journal/`；測試：`tests/unit/journal*.test.ts`、`tests/db/`、`tests/e2e/sync.spec.ts`。
