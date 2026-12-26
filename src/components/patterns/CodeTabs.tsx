'use client';

import { useEffect, useState, type ReactNode } from 'react';

export interface CodeTab {
  id: string;
  label: string;
  /** 伺服器端已經渲染好的 Python 程式碼區塊 */
  python: ReactNode;
  /** 沒有 C++ 版本時為 null */
  cpp: ReactNode | null;
}

type Lang = 'python' | 'cpp';
const STORAGE_KEY = 'pattern-code-lang';

/** 程式碼分頁：上方切換模板／各例題，右側切換 Python 與 C++（記住選擇） */
export default function CodeTabs({ tabs }: { tabs: CodeTab[] }) {
  const [active, setActive] = useState(tabs[0]?.id);
  const [pref, setPref] = useState<Lang>('python');

  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved === 'python' || saved === 'cpp') setPref(saved);
    } catch {
      // 無法讀取偏好時維持預設的 Python
    }
  }, []);

  const choose = (lang: Lang) => {
    setPref(lang);
    try {
      localStorage.setItem(STORAGE_KEY, lang);
    } catch {
      // 儲存失敗不影響使用
    }
  };

  const tab = tabs.find((t) => t.id === active) ?? tabs[0];
  if (!tab) return null;
  const showCpp = pref === 'cpp' && tab.cpp !== null;

  return (
    <div className="pt-codewrap">
      <div className="pt-tabbar">
        <div className="pt-tabs" role="tablist" aria-label="模板與例題">
          {tabs.map((t) => (
            <button
              key={t.id}
              type="button"
              role="tab"
              className="pt-tab"
              aria-selected={t.id === tab.id}
              onClick={() => setActive(t.id)}
            >
              {t.label}
            </button>
          ))}
        </div>
        <div className="pt-lang" role="group" aria-label="程式語言">
          <button type="button" aria-pressed={pref === 'python'} onClick={() => choose('python')}>
            Python
          </button>
          <button type="button" aria-pressed={pref === 'cpp'} onClick={() => choose('cpp')}>
            C++
          </button>
        </div>
      </div>
      {pref === 'cpp' && tab.cpp === null && (
        <p className="pt-hint">這一題還沒有 C++ 版本，先顯示 Python。</p>
      )}
      <div role="tabpanel">{showCpp ? tab.cpp : tab.python}</div>
    </div>
  );
}
