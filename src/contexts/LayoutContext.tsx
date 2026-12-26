"use client";

import React, { createContext, useContext, useState, useEffect, useMemo, useCallback, ReactNode } from 'react';
import { usePathname } from 'next/navigation';
import { TopicProgress } from '../types';
import { useLocalStorage } from '../hooks/useLocalStorage';
import { topics } from '../data/topics';
import { applyProgress } from '../lib/progress';
import { useAuth } from '../hooks/useAuth';
import { build, compress, emptyStore, ProgressStore, STORE_KEY, summarize, type Catalog, type TopicSummary } from '../lib/progressStore';
import { ArticleNode } from '../lib/articles';

const LEGACY_V3_KEY = "leetcode-tracker-progress-v3";
const OLD_STORAGE_KEY = "leetcode-tracker-progress";
const MIGRATED_KEY = "leetcode-tracker-migrated";

/** 題庫約 800 KB，只在需要題目內容時才載入；首頁與文章頁都用不到 */
export function loadCatalog(): Promise<Catalog> {
  return import('../data/allTopicsData').then((m) => m.allTopicsData);
}

/** 還有舊版進度沒搬過來時，需要題庫才能轉換 */
function hasLegacyProgress(): boolean {
  return (
    (!localStorage.getItem(STORE_KEY) && !!localStorage.getItem(LEGACY_V3_KEY)) ||
    (!!localStorage.getItem(OLD_STORAGE_KEY) && !localStorage.getItem(MIGRATED_KEY))
  );
}

/** 舊版格式轉成新的儲存格式；舊資料保留不刪，作為備份 */
function migrateStorage(catalog: Catalog): ProgressStore | null {
  try {
    let store: ProgressStore | null = null;
    const v3 = localStorage.getItem(LEGACY_V3_KEY);
    if (!localStorage.getItem(STORE_KEY) && v3) {
      store = compress(JSON.parse(v3), catalog);
    }
    const old = localStorage.getItem(OLD_STORAGE_KEY);
    if (old && !localStorage.getItem(MIGRATED_KEY)) {
      const current = store ?? JSON.parse(localStorage.getItem(STORE_KEY) ?? 'null') ?? emptyStore;
      const oldData: TopicProgress[] = JSON.parse(old);
      const merged = build(catalog, current).map((tp) => {
        const source = oldData.find((o) => o.topicId === tp.topicId);
        return source ? applyProgress(tp, source, 'union') : tp;
      });
      store = compress(merged, catalog);
      localStorage.setItem(MIGRATED_KEY, '1');
    }
    return store;
  } catch (e) {
    console.error('Failed to migrate old progress:', e);
    return null;
  }
}

interface LayoutContextType {
  // Tab state
  activeTab: string | number;
  setActiveTab: (tab: string | number) => void;
  /** 刷題模組上次停留的主題、進度模組上次停留的子分頁（切換模組時回到原處） */
  practiceTab: number;
  progressView: 'dashboard' | 'analytics';

  // Sidebar state
  sidebarCollapsed: boolean;
  setSidebarCollapsed: (collapsed: boolean) => void;
  sidebarWidth: number;
  setSidebarWidth: (width: number) => void;
  mobileDrawerOpen: boolean;
  setMobileDrawerOpen: (open: boolean) => void;

  // TreeView state
  expandedItems: string[];
  setExpandedItems: (items: string[]) => void;

  // Progress data
  topicProgress: TopicProgress[];
  setTopicProgress: (update: TopicProgress[] | ((prev: TopicProgress[]) => TopicProgress[])) => void;
  /** 各主題完成數；不需要題庫，首頁直接可用 */
  topicSummaries: TopicSummary[];
  /** 題庫與本地進度都已載入 */
  progressReady: boolean;

  // Article tree
  articleTree: ArticleNode[];
  setArticleTree: (tree: ArticleNode[]) => void;

  // Loading state
  isClient: boolean;
}

const LayoutContext = createContext<LayoutContextType | undefined>(undefined);

export const useLayout = () => {
  const context = useContext(LayoutContext);
  if (!context) {
    throw new Error('useLayout must be used within LayoutProvider');
  }
  return context;
};

interface LayoutProviderProps {
  children: ReactNode;
}

export const LayoutProvider: React.FC<LayoutProviderProps> = ({ children }) => {
  const pathname = usePathname();
  const { canSync } = useAuth();
  const [activeTab, setActiveTab] = useState<string | number>("home");
  const [practiceTab, setPracticeTab] = useState<number>(topics[0]?.id ?? 1);
  const [progressView, setProgressView] = useState<'dashboard' | 'analytics'>('dashboard');
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [sidebarWidth, setSidebarWidth] = useState(280);
  const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false);
  const [expandedItems, setExpandedItems] = useState<string[]>([]);
  const [articleTree, setArticleTree] = useState<ArticleNode[]>([]);
  const [isClient, setIsClient] = useState(false);

  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [store, setStore] = useLocalStorage<ProgressStore>(STORE_KEY, emptyStore);

  const topicProgress = useMemo(
    () => (catalog ? build(catalog, store) : []),
    [catalog, store]
  );

  const setTopicProgress = useCallback(
    (update: TopicProgress[] | ((prev: TopicProgress[]) => TopicProgress[])) => {
      if (!catalog) return;
      setStore((prev) => {
        const next = typeof update === 'function' ? update(build(catalog, prev)) : update;
        return compress(next, catalog);
      });
    },
    [catalog, setStore]
  );

  const topicSummaries = useMemo(() => summarize(store), [store]);

  // 刷題、進度、技巧課程會用到題目內容；登入後對帳與舊資料轉換也需要題庫
  const needsCatalog =
    isClient &&
    (canSync ||
      (pathname === '/' ? activeTab !== 'home' : pathname.startsWith('/patterns')) ||
      hasLegacyProgress());
  useEffect(() => {
    if (!needsCatalog || catalog) return;
    let cancelled = false;
    loadCatalog()
      .then((data) => !cancelled && setCatalog(data))
      .catch((err) => console.error('Failed to load problem catalog:', err));
    return () => {
      cancelled = true;
    };
  }, [needsCatalog, catalog]);

  useEffect(() => {
    if (!catalog || !isClient) return;
    const migrated = migrateStorage(catalog);
    if (migrated) setStore(migrated);
  }, [catalog, isClient, setStore]);

  // 記住各模組上次停留的地方
  useEffect(() => {
    if (typeof activeTab === 'number') setPracticeTab(activeTab);
    else if (activeTab === 'dashboard' || activeTab === 'analytics') setProgressView(activeTab);
  }, [activeTab]);

  // 首頁的刷題與進度分頁都在網址 `/` 上：把目前的分頁寫進 ?tab=，重新整理或分享網址時回到同一頁
  useEffect(() => {
    if (!isClient || window.location.pathname !== '/') return;
    const url = activeTab === 'home' ? '/' : `/?tab=${activeTab}`;
    if (window.location.pathname + window.location.search !== url) {
      window.history.replaceState(window.history.state, '', url);
    }
  }, [activeTab, isClient, pathname]);

  // Client-side only effects
  useEffect(() => {
    setIsClient(true);

    // 從 URL 讀取 tab（主題 id 或頁面名稱）
    const tab = new URLSearchParams(window.location.search).get('tab');
    if (tab && ['home', 'dashboard', 'analytics'].includes(tab)) {
      setActiveTab(tab);
    } else if (tab && topics.some((t) => String(t.id) === tab)) {
      setActiveTab(Number(tab));
    }

    // Load expanded items from localStorage
    const savedExpanded = localStorage.getItem('treeview-expanded');
    if (savedExpanded) {
      try {
        setExpandedItems(JSON.parse(savedExpanded));
      } catch (e) {
        console.error('Failed to parse expanded items:', e);
      }
    }

    // Load sidebar width from localStorage
    const savedWidth = localStorage.getItem('sidebar-width');
    if (savedWidth) {
      const width = parseInt(savedWidth, 10);
      if (width >= 200 && width <= 500) {
        setSidebarWidth(width);
      }
    }

    // Load article tree from pre-generated static JSON
    fetch('/article-tree.json')
      .then(res => res.json())
      .then(data => setArticleTree(data || []))
      .catch(err => console.error('Failed to load article tree:', err));
  }, []);

  // Save expanded items to localStorage
  useEffect(() => {
    if (isClient) {
      localStorage.setItem('treeview-expanded', JSON.stringify(expandedItems));
    }
  }, [expandedItems, isClient]);

  // Save sidebar width to localStorage
  useEffect(() => {
    if (isClient && sidebarWidth !== 280) {
      localStorage.setItem('sidebar-width', sidebarWidth.toString());
    }
  }, [sidebarWidth, isClient]);

  const progressReady = isClient && catalog !== null;

  const value = useMemo<LayoutContextType>(
    () => ({
      activeTab,
      setActiveTab,
      practiceTab,
      progressView,
      sidebarCollapsed,
      setSidebarCollapsed,
      sidebarWidth,
      setSidebarWidth,
      mobileDrawerOpen,
      setMobileDrawerOpen,
      expandedItems,
      setExpandedItems,
      topicProgress,
      setTopicProgress,
      topicSummaries,
      progressReady,
      articleTree,
      setArticleTree,
      isClient,
    }),
    [
      activeTab,
      practiceTab,
      progressView,
      sidebarCollapsed,
      sidebarWidth,
      mobileDrawerOpen,
      expandedItems,
      topicProgress,
      setTopicProgress,
      topicSummaries,
      progressReady,
      articleTree,
      isClient,
    ]
  );

  return <LayoutContext.Provider value={value}>{children}</LayoutContext.Provider>;
};