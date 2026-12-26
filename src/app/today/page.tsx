import type { Metadata } from 'next';
import TodayView from '@/features/review/TodayView';

export const metadata: Metadata = {
  title: '今日',
  description: '今天該複習的題目，以及接下來的新題。',
};

export default function TodayPage() {
  return <TodayView />;
}
