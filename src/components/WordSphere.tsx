"use client";

import React, { useEffect, useRef } from 'react';

/**
 * 由演算法詞彙組成的旋轉球體。每個詞對應題庫的一個主題，前半球的詞可以點擊。
 * 球體會自己慢慢轉，也可以用滑鼠或手指拖著轉（放開後帶慣性，再慢慢回到原本的速度）。
 * 每個字元都貼在球面上繪製：沿緯線排列，依該點切平面的投影變形，
 * 所以字會隨球面彎曲、在邊緣被壓扁；背面的字從內側看過去是左右相反的。
 * openness：0 = 完整球體，約 0.25 = 半展開（游標停在選單上），1 = 完全張開（進入頁面）。
 */

export interface SphereWord {
  text: string;
  topic: number;
}

/** 各主題的代表詞彙（台灣慣用說法） */
export const SPHERE_WORDS: SphereWord[] = [
  ...['滑動視窗', '雙指標', '三指標', '同向雙指標'].map((text) => ({ text, topic: 1 })),
  ...['二元搜尋', '二分答案', '第 K 小', '最小化最大值'].map((text) => ({ text, topic: 2 })),
  ...['單調堆疊', '矩形面積', '貢獻法', '最小字典序'].map((text) => ({ text, topic: 3 })),
  ...['網格圖', '網格 BFS', '島嶼問題', '網格 DFS'].map((text) => ({ text, topic: 4 })),
  ...['位元運算', 'XOR', '試填法', '拆位'].map((text) => ({ text, topic: 5 })),
  ...['Dijkstra', '拓撲排序', 'BFS', '最小生成樹', 'DFS'].map((text) => ({ text, topic: 6 })),
  ...['動態規劃', '背包', '區間 DP', '數位 DP', '記憶化搜尋'].map((text) => ({ text, topic: 7 })),
  ...['並查集', '前綴和', '線段樹', '字典樹', '樹狀陣列'].map((text) => ({ text, topic: 8 })),
  ...['數論', '快速冪', '組合數學', '博弈'].map((text) => ({ text, topic: 9 })),
  ...['貪心', '反悔貪心', '構造', '區間貪心'].map((text) => ({ text, topic: 10 })),
  ...['回溯', '二元樹', '鏈結串列', 'LCA'].map((text) => ({ text, topic: 11 })),
  ...['KMP', '字串雜湊', 'Manacher', 'Z 函數'].map((text) => ({ text, topic: 12 })),
];

const FONT = '-apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang TC", "Noto Sans TC", "Microsoft JhengHei", sans-serif';
const INK = [29, 29, 31];
const ACCENT = [0, 113, 227];
const PITCH = 0.3; // 略為俯視
const MAX_PITCH = 1.1; // 上下拖曳最多傾斜到這個角度
const DRAG_THRESHOLD = 6; // 移動超過幾 px 算拖曳（不算點擊）
const SPEED = 0.18; // 弧度／秒，正值＝正面朝右
const GOLDEN_ANGLE = Math.PI * (3 - Math.sqrt(5));
const MAX_LAT = 0.9; // 詞的中心最多到 sin(緯度) = 0.9，避免在極點被拉得太長
const CAMERA = 3.4; // 相機距離（以球半徑為單位）
/** 深度高於此值（前半球）才可以點 */
const CLICKABLE_DEPTH = 0.6;

type Vec3 = [number, number, number];

interface Glyph {
  ch: string;
  lon: number; // 相對詞中心的經度偏移由版面計算後的絕對經度
  lat: number;
}

interface Placed {
  word: SphereWord;
  lon: number;
  lat: number;
  glyphs: Glyph[];
}

interface HitBox {
  index: number;
  topic: number;
  left: number;
  right: number;
  top: number;
  bottom: number;
  z: number;
}

/** 同一主題的詞彙交錯排列，在球面上分散開來 */
function interleave(words: SphereWord[]): SphereWord[] {
  const groups = new Map<number, SphereWord[]>();
  for (const w of words) groups.set(w.topic, [...(groups.get(w.topic) ?? []), w]);
  const lists = [...groups.values()];
  const out: SphereWord[] = [];
  for (let i = 0; out.length < words.length; i++) {
    for (const list of lists) if (list[i]) out.push(list[i]);
  }
  return out;
}

/** 經緯度 → 單位球面上的點 */
function onSphere(lon: number, lat: number): Vec3 {
  return [Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon)];
}

interface WordSphereProps {
  openness?: number;
  initialOpenness?: number;
  onHoverTopic?: (topic: number | null) => void;
  onSelectTopic?: (topic: number) => void;
}

const WordSphere: React.FC<WordSphereProps> = ({
  openness = 0,
  initialOpenness = 0.55,
  onHoverTopic,
  onSelectTopic,
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const targetRef = useRef(openness);
  targetRef.current = openness;
  const hoverCb = useRef(onHoverTopic);
  hoverCb.current = onHoverTopic;
  const selectCb = useRef(onSelectTopic);
  selectCb.current = onSelectTopic;

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext('2d');
    if (!canvas || !ctx) return;

    let width = 0;
    let height = 0;
    let size = 0;
    let dpr = 1;
    let baseFont = 16;
    let placed: Placed[] = [];
    let boxes: HitBox[] = [];
    let hovered = -1;
    let pointer: { x: number; y: number } | null = null;

    const layout = () => {
      const rect = canvas.getBoundingClientRect();
      width = rect.width;
      height = rect.height;
      // 球的直徑：視窗較短邊的 70%（手機 88%），最大 600px
      const narrow = width < 600;
      size = Math.min(Math.min(width, height) * (narrow ? 0.88 : 0.7), 600);
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      baseFont = Math.max(11, size / 30);
      ctx.font = `500 ${baseFont}px ${FONT}`;
      const R = size * 0.42; // 球面上 1 單位 = R px

      // 手機上只放每個主題的前 3 個詞，避免擠在一起
      const words = interleave(SPHERE_WORDS).slice(0, narrow ? 36 : SPHERE_WORDS.length);
      const n = words.length;
      placed = words.map((word, i) => {
        // 費氏球面分布：詞與詞的間距大致相等
        const y = MAX_LAT * (1 - (2 * (i + 0.5)) / n);
        const lat = Math.asin(y);
        const lon = i * GOLDEN_ANGLE;

        // 沿緯線排字：每個字元的弧長＝它的字寬
        const chars = [...word.text];
        const widths = chars.map((c) => ctx.measureText(c).width);
        const total = widths.reduce((a, b) => a + b, 0);
        const ringRadius = R * Math.cos(lat);
        let cursor = -total / 2;
        const glyphs = chars.map((ch, k) => {
          const center = cursor + widths[k] / 2;
          cursor += widths[k];
          // 從球外看，正面的「西」朝畫面右方，所以字往西排才是由左往右讀
          return { ch, lon: lon - center / ringRadius, lat };
        });
        return { word, lon, lat, glyphs };
      });
    };

    let rotation = 0;
    let pitch = PITCH;
    let speedMul = 1;
    // 拖曳：spin 是放開時的慣性角速度（弧度／秒），之後逐漸衰減
    let spin = 0;
    let drag: { id: number; x: number; y: number; t: number; moved: number } | null = null;
    let suppressClick = false;
    let open = initialOpenness;
    let last = performance.now();
    let frame = 0;

    const hitTest = () => {
      if (!pointer || drag || open > 0.15) return -1;
      let best: HitBox | null = null;
      for (const b of boxes) {
        if (pointer.x >= b.left && pointer.x <= b.right && pointer.y >= b.top && pointer.y <= b.bottom) {
          if (!best || b.z > best.z) best = b;
        }
      }
      return best ? best.index : -1;
    };

    const draw = () => {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const fade = 1 - open * open;
      boxes = [];
      if (fade <= 0.01) return;

      const R = size * 0.42 * (1 + open * 0.5);
      const cx = width / 2;
      const cy = height * 0.46; // 球心略高，下方留給選單
      const cosR = Math.cos(rotation);
      const sinR = Math.sin(rotation);
      const cosP = Math.cos(pitch);
      const sinP = Math.sin(pitch);

      // 單位球上的點（加上張開時的上下位移）→ 畫面座標
      const project = (v: Vec3, split: number) => {
        // 繞 Y 軸旋轉（rotation 遞增時正面朝右）
        const x = v[0] * cosR + v[2] * sinR;
        const z = -v[0] * sinR + v[2] * cosR;
        const yw = -(v[1] + split);
        // 略為俯視
        const y = yw * cosP - z * sinP;
        const zz = yw * sinP + z * cosP;
        const s = CAMERA / (CAMERA - zz);
        return { x: cx + x * R * s, y: cy + y * R * s, z: zz, s };
      };

      const order = placed
        .map((p, index) => {
          const split = Math.sign(p.lat) * 0.45 * open; // 張開：上下分開
          const c = project(onSphere(p.lon, p.lat), split);
          return { p, index, split, z: c.z, depth: (c.z + 1) / 2 };
        })
        .sort((a, b) => a.z - b.z);

      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = `500 ${baseFont}px ${FONT}`;
      const eps = 0.01;

      for (const it of order) {
        const isHover = it.index === hovered;
        const alpha = fade * (isHover ? 1 : 0.06 + 0.94 * it.depth * it.depth);
        const [r, g, b] = isHover ? ACCENT : INK;
        ctx.fillStyle = `rgba(${r}, ${g}, ${b}, ${alpha})`;
        // 遠處的字略小，懸停的字略大
        const grow = (0.7 + 0.3 * it.depth) * (isHover ? 1.1 : 1);

        let left = Infinity;
        let right = -Infinity;
        let top = Infinity;
        let bottom = -Infinity;

        for (const gl of it.p.glyphs) {
          const v = onSphere(gl.lon, gl.lat);
          // 該點的切平面基底：西（沿緯線，文字前進方向）與北（沿經線）
          const west: Vec3 = [Math.sin(gl.lon), 0, -Math.cos(gl.lon)];
          const north: Vec3 = [
            -Math.sin(gl.lat) * Math.cos(gl.lon),
            Math.cos(gl.lat),
            -Math.sin(gl.lat) * Math.sin(gl.lon),
          ];
          const p0 = project(v, it.split);
          const pe = project([v[0] + west[0] * eps, v[1] + west[1] * eps, v[2] + west[2] * eps], it.split);
          const pn = project([v[0] + north[0] * eps, v[1] + north[1] * eps, v[2] + north[2] * eps], it.split);
          // 字元座標（1 px）→ 畫面：x 沿西方，y 沿南方（畫面 y 向下）
          const k = grow / (eps * R);
          const ax = (pe.x - p0.x) * k;
          const ay = (pe.y - p0.y) * k;
          const bx = -(pn.x - p0.x) * k;
          const by = -(pn.y - p0.y) * k;
          ctx.setTransform(ax * dpr, ay * dpr, bx * dpr, by * dpr, p0.x * dpr, p0.y * dpr);
          ctx.fillText(gl.ch, 0, 0);

          const half = (baseFont * grow * p0.s) / 2;
          left = Math.min(left, p0.x - half);
          right = Math.max(right, p0.x + half);
          top = Math.min(top, p0.y - half);
          bottom = Math.max(bottom, p0.y + half);
        }

        if (it.depth > CLICKABLE_DEPTH) {
          boxes.push({
            index: it.index,
            topic: it.p.word.topic,
            left: left - 6,
            right: right + 6,
            top: top - 6,
            bottom: bottom + 6,
            z: it.z,
          });
        }
      }
    };

    const updateHover = () => {
      const next = hitTest();
      if (next !== hovered) {
        hovered = next;
        canvas.style.cursor = drag ? 'grabbing' : hovered >= 0 ? 'pointer' : 'grab';
        hoverCb.current?.(hovered >= 0 ? placed[hovered].word.topic : null);
      }
    };

    const tick = (now: number) => {
      const dt = Math.min((now - last) / 1000, 0.05);
      last = now;
      open += (targetRef.current - open) * (1 - Math.exp(-dt * 5.5));
      // 停在詞上時平滑停下，詞會留在游標底下方便點擊；張開時加速
      const targetSpeed = hovered >= 0 || drag ? 0 : 1 + open * 1.5;
      speedMul += (targetSpeed - speedMul) * (1 - Math.exp(-dt * 6));
      if (!drag) {
        rotation += dt * (SPEED * speedMul + spin);
        spin *= Math.exp(-dt * 1.8);
        // 沒在拖的時候，傾斜角慢慢回到預設的俯視角度
        pitch += (PITCH - pitch) * (1 - Math.exp(-dt * 0.8));
      }
      draw();
      updateHover();
      frame = requestAnimationFrame(tick);
    };

    const toLocal = (e: PointerEvent | MouseEvent) => {
      const rect = canvas.getBoundingClientRect();
      return { x: e.clientX - rect.left, y: e.clientY - rect.top };
    };
    const radiusPx = () => Math.max(size * 0.42, 1);
    const onDown = (e: PointerEvent) => {
      if (e.button !== 0) return;
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now(), moved: 0 };
      spin = 0;
      suppressClick = false;
    };
    const onMove = (e: PointerEvent) => {
      pointer = toLocal(e);
      if (drag && e.pointerId === drag.id) {
        const now = performance.now();
        const dx = e.clientX - drag.x;
        const dy = e.clientY - drag.y;
        drag.moved += Math.abs(dx) + Math.abs(dy);
        if (drag.moved > DRAG_THRESHOLD) {
          if (!canvas.hasPointerCapture(e.pointerId)) canvas.setPointerCapture(e.pointerId);
          // 往右拖，正面跟著往右轉；往下拖，上半球轉向自己
          const dRot = dx / radiusPx();
          rotation += dRot;
          pitch = Math.max(-MAX_PITCH, Math.min(MAX_PITCH, pitch + dy / radiusPx()));
          const dt = Math.max((now - drag.t) / 1000, 0.008);
          spin = spin * 0.6 + (dRot / dt) * 0.4;
          hovered = -1;
          canvas.style.cursor = 'grabbing';
          hoverCb.current?.(null);
        }
        drag.x = e.clientX;
        drag.y = e.clientY;
        drag.t = now;
        return;
      }
      updateHover();
    };
    const onUp = (e: PointerEvent) => {
      if (!drag || e.pointerId !== drag.id) return;
      const dragged = drag.moved > DRAG_THRESHOLD;
      // 停下來一下才放開就不帶慣性
      if (performance.now() - drag.t > 80) spin = 0;
      spin = Math.max(-6, Math.min(6, spin));
      drag = null;
      if (canvas.hasPointerCapture(e.pointerId)) canvas.releasePointerCapture(e.pointerId);
      suppressClick = dragged;
      if (!dragged) spin = 0;
      canvas.style.cursor = 'grab';
      updateHover();
    };
    const onLeave = () => {
      pointer = null;
      if (!drag) updateHover();
    };
    const onClick = (e: MouseEvent) => {
      if (suppressClick) {
        suppressClick = false;
        return;
      }
      pointer = toLocal(e);
      const index = hitTest();
      if (index >= 0) selectCb.current?.(placed[index].word.topic);
    };

    layout();
    draw();
    frame = requestAnimationFrame(tick);
    canvas.style.cursor = 'grab';
    canvas.addEventListener('pointerdown', onDown);
    canvas.addEventListener('pointermove', onMove);
    canvas.addEventListener('pointerup', onUp);
    canvas.addEventListener('pointercancel', onUp);
    canvas.addEventListener('pointerleave', onLeave);
    canvas.addEventListener('click', onClick);
    const observer = new ResizeObserver(layout);
    observer.observe(canvas);

    return () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
      canvas.removeEventListener('pointerdown', onDown);
      canvas.removeEventListener('pointermove', onMove);
      canvas.removeEventListener('pointerup', onUp);
      canvas.removeEventListener('pointercancel', onUp);
      canvas.removeEventListener('pointerleave', onLeave);
      canvas.removeEventListener('click', onClick);
    };
  }, [initialOpenness]);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden
      style={{ width: '100%', height: '100%', display: 'block', touchAction: 'none' }}
    />
  );
};

export default WordSphere;
