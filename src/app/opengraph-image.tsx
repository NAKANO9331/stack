import { OG_SIZE, ogImage } from '@/lib/ogImage';

export const alt = 'Stack：LeetCode 刷題進度與演算法學習';
export const size = OG_SIZE;
export const contentType = 'image/png';

export default function Image() {
  return ogImage({ kicker: 'LeetCode 刷題與演算法', title: '依主題刷題，看懂每個技巧' });
}
