"use client";

import dynamic from "next/dynamic";
import { topics } from "../data/topics";
import HomePage from "@/components/practice/HomePage";
import Loading from "@/components/layout/Loading";
import { useLayout } from "../contexts/LayoutContext";

// 首頁用不到這三頁，進入時才下載
const TopicTabStructured = dynamic(() => import("@/components/practice/TopicTabStructured"), { loading: () => <Loading /> });
const Dashboard = dynamic(() => import("@/components/progress/Dashboard"), { loading: () => <Loading /> });
const Analytics = dynamic(() => import("@/components/progress/Analytics"), { loading: () => <Loading /> });

export default function Home() {
  const { activeTab, topicProgress, progressReady } = useLayout();

  if (activeTab === "home") return <HomePage />;
  if (!progressReady) return <Loading />;
  if (activeTab === "dashboard") return <Dashboard topics={topics} topicProgress={topicProgress} />;
  if (activeTab === "analytics") return <Analytics topicProgress={topicProgress} />;

  const topic = topics.find((t) => t.id === activeTab);
  if (!topic) return null;
  const chapters = topicProgress.find((tp) => tp.topicId === topic.id)?.chapters ?? [];
  return <TopicTabStructured key={topic.id} topic={topic} chapters={chapters} />;
}
