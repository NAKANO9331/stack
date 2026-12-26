// Stack 標誌：一條螺旋線從球的底部繞到頂端（64×64 座標）。
// 背面的線段畫淡，正面的線段畫實並墊白色細縫，交叉處才清楚；顏色由下（藍）往上（深灰）漸變。
const BLUE = [0, 113, 227];
const INK = [29, 29, 31];

function spiralSegments({ R = 28.5, turns = 4.5, latMax = 78, pitch = 0.42, samples = 240 } = {}) {
  const L = (latMax * Math.PI) / 180;
  const cosP = Math.cos(pitch);
  const sinP = Math.sin(pitch);
  const pts = [];
  for (let i = 0; i <= samples; i++) {
    const t = i / samples;
    const lat = -L + 2 * L * t;
    const lon = turns * 2 * Math.PI * t;
    const x = Math.cos(lat) * Math.cos(lon);
    const y = Math.sin(lat);
    const z = Math.cos(lat) * Math.sin(lon);
    // 略為俯視：繞 X 軸旋轉
    const y2 = y * cosP - z * sinP;
    const z2 = y * sinP + z * cosP;
    pts.push({ x: 32 + x * R, y: 32 - y2 * R, z: z2, t });
  }
  // 依正面／背面切成連續的線段
  const segs = [];
  let cur = null;
  for (const p of pts) {
    const front = p.z >= 0;
    if (!cur || cur.front !== front) {
      if (cur) cur.pts.push(p); // 接上下一段的起點，線段之間不留縫
      cur = { front, pts: cur ? [cur.pts[cur.pts.length - 1], p] : [p] };
      segs.push(cur);
    } else cur.pts.push(p);
  }
  return segs;
}

const mix = (t) => {
  const c = BLUE.map((b, i) => Math.round(b + (INK[i] - b) * Math.min(1, Math.max(0, t))));
  return `rgb(${c.join(',')})`;
};
const d = (pts) => 'M' + pts.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join('L');
const length = (pts) => pts.reduce((s, p, i) => (i ? s + Math.hypot(p.x - pts[i - 1].x, p.y - pts[i - 1].y) : 0), 0);

/** SVG 內容（不含外層 svg） */
function spiralMarkup({ stroke = 3.6, gap = 2.4, bg = '#FFFFFF', backOpacity = 0.25, ...geo } = {}) {
  const segs = spiralSegments(geo);
  const color = (s) => mix((s.pts[0].t + s.pts[s.pts.length - 1].t) / 2 * 1.35 - 0.15);
  const back = segs
    .filter((s) => !s.front)
    .map((s) => `<path d="${d(s.pts)}" stroke="${color(s)}" stroke-opacity="${backOpacity}"/>`)
    .join('');
  const front = segs
    .filter((s) => s.front)
    .map((s) => {
      const len = length(s.pts);
      const trim = Math.min(stroke * 1.4, len * 0.2);
      return (
        `<path d="${d(s.pts)}" stroke="${bg}" stroke-width="${stroke + gap}" stroke-linecap="butt" stroke-dasharray="0 ${trim.toFixed(2)} ${(len - 2 * trim).toFixed(2)} ${(trim + 1).toFixed(2)}"/>` +
        `<path d="${d(s.pts)}" stroke="${color(s)}"/>`
      );
    })
    .join('');
  return `<g fill="none" stroke-linecap="butt" stroke-linejoin="round" stroke-width="${stroke}">${back}${front}</g>`;
}

module.exports = { spiralMarkup, spiralSegments };
