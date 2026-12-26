"use client";

import React, { createContext, useContext, useState, useEffect, useMemo, ReactNode } from 'react';
import { usePathname } from 'next/navigation';
import { TopicProgress } from '../types';
import { topics } from '../data/topics';
import { useProblemRecords } from '../features/journal/useJournal';
import { buildProgress, currentTopic, summarizeTopics, type Catalog, type TopicMembers, type TopicSummary } from '../features/catalog/progress';
import { ArticleNode } from '../lib/articles';

/** 題庫約 800 KB，只在需要題目內容時才載入；首頁、課程與文章都用不到 */
export function loadCatalog(): Promise<Catalog> {
  return import('../data/allTopicsData').then((m) => m.allTopicsData);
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
  /** 各主題完成數；不需要題庫，首頁直接可用 */
  topicSummaries: TopicSummary[];
  /** 最近作答的主題 */
  currentTopicId: number;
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
  const records = useProblemRecords();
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
  const [members, setMembers] = useState<TopicMembers>({});

  const topicProgress = useMemo(
    () => (catalog ? buildProgress(catalog, records) : []),
    [catalog, records]
  );

  const topicSummaries = useMemo(() => summarizeTopics(members, records), [members, records]);
  const currentTopicId = useMemo(() => currentTopic(members, records), [members, records]);
  useEffect(() => {
    import('../data/topicMembers.json').then((m) => setMembers(m.default)).catch((err) => console.error('Failed to load topic members:', err));
  }, []);

  const needsCatalog =
    isClient && (pathname === '/' ? activeTab !== 'home' : pathname === '/today');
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
      topicSummaries,
      currentTopicId,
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
      topicSummaries,
      currentTopicId,
      progressReady,
      articleTree,
      isClient,
    ]
  );

  return <LayoutContext.Provider value={value}>{children}</LayoutContext.Provider>;
};