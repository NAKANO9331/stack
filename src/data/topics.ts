export interface Topic {
  id: number;
  name: string;
}

/** 刷題主題；id 對應題庫 allTopicsData 的順序（從 1 開始），不可更動 */
export const topics: Topic[] = [
  { id: 1, name: '滑動視窗與雙指標' },
  { id: 2, name: '二分搜尋' },
  { id: 3, name: '單調堆疊' },
  { id: 4, name: '網格圖' },
  { id: 5, name: '位元運算' },
  { id: 6, name: '圖論' },
  { id: 7, name: '動態規劃' },
  { id: 8, name: '常用資料結構' },
  { id: 9, name: '數學' },
  { id: 10, name: '貪心與思維' },
  { id: 11, name: '鏈結串列、二元樹與回溯' },
  { id: 12, name: '字串' },
];
