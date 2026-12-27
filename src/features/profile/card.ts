import { fontSans } from '@/theme';
import { heatColor, type PublicStats } from './stats';

const WIDTH = 480;
const HEIGHT = 236;
const CELL = 11;
const STEP = 14;
const CARD_WEEKS = 31;

/** 貼在 GitHub README 的進度卡片。handle 只含英數與連字號，不需要跳脫 */
export function renderCard(handle: string, stats: PublicStats): string {
  const metrics = [
    { label: '已完成', value: stats.completed, unit: '題' },
    { label: '複習', value: stats.reviews, unit: '次' },
    { label: '目前連續', value: stats.streak.current, unit: '天' },
    { label: '最長連續', value: stats.streak.longest, unit: '天' },
  ];
  const lastWeek = Math.floor((stats.days.length - 1) / 7);
  const cells = stats.days
    .map((d, i) => ({ ...d, x: Math.floor(i / 7) - lastWeek + CARD_WEEKS - 1, y: i % 7 }))
    .filter((d) => d.x >= 0)
    .map((d) => `<rect x="${24 + d.x * STEP}" y="${120 + d.y * STEP}" width="${CELL}" height="${CELL}" rx="2.5" fill="${heatColor(d.count)}"/>`)
    .join('');
  const summary = metrics.map((m) => `${m.label} ${m.value} ${m.unit}`).join('，');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${WIDTH}" height="${HEIGHT}" viewBox="0 0 ${WIDTH} ${HEIGHT}" role="img" aria-label="${handle} 的刷題歷程：${summary}" font-family="${fontSans.replace('var(--font-inter), ', '').replaceAll('"', "'")}">
<rect x=".5" y=".5" width="${WIDTH - 1}" height="${HEIGHT - 1}" rx="12" fill="#fff" stroke="#d2d2d7"/>
<text x="24" y="34" font-size="13" font-weight="600" fill="#1d1d1f">Stack 刷題歷程</text>
<text x="${WIDTH - 24}" y="34" font-size="13" fill="#6e6e73" text-anchor="end">${handle}</text>
${metrics
  .map(
    (m, i) => `<g transform="translate(${24 + i * 112} 0)"><text y="66" font-size="12" fill="#6e6e73">${m.label}</text><text y="95" font-size="24" font-weight="700" fill="#1d1d1f">${m.value}<tspan dx="4" font-size="12" font-weight="400" fill="#6e6e73">${m.unit}</tspan></text></g>`
  )
  .join('\n')}
${cells}
</svg>`;
}
