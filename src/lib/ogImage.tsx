import fs from 'node:fs/promises';
import path from 'node:path';
import { ImageResponse } from 'next/og';
import { decompress } from 'wawoff2';

export const OG_SIZE = { width: 1200, height: 630 };

const FONT_DIR = path.join(process.cwd(), 'node_modules/@fontsource/noto-sans-tc');
type Face = { file: string; ranges: [number, number][] };
let faces: Promise<Face[]> | undefined;

/** 中文字型分成約一百個小檔，從 CSS 的 unicode-range 找出每個檔案涵蓋的字 */
function loadFaces(): Promise<Face[]> {
  faces ??= fs.readFile(path.join(FONT_DIR, '700.css'), 'utf-8').then((css) =>
    [...css.matchAll(/url\(\.\/(files\/[^)]+\.woff2)\)[^}]*unicode-range:\s*([^;}]+)/g)].map(([, file, range]) => ({
      file,
      ranges: range.split(',').map((part) => {
        const [from, to] = part.trim().replace(/^U\+/i, '').split('-');
        return [parseInt(from, 16), parseInt(to ?? from, 16)] as [number, number];
      }),
    }))
  );
  return faces;
}

const fontCache = new Map<string, Promise<ArrayBuffer>>();
let queue: Promise<unknown> = Promise.resolve();

/** 解壓器共用同一塊 WebAssembly 記憶體，必須逐一執行並立刻複製結果 */
function loadFont(file: string): Promise<ArrayBuffer> {
  let font = fontCache.get(file);
  if (!font) {
    font = queue.then(async () => {
      const ttf = await decompress(await fs.readFile(path.join(FONT_DIR, file)));
      return Uint8Array.from(ttf).buffer;
    });
    queue = font.catch(() => undefined);
    fontCache.set(file, font);
  }
  return font;
}

/** 只載入這段文字用到的字型檔（圖片函式庫不支援 woff2，先解壓成 ttf） */
async function fontsFor(text: string) {
  const files = new Set<string>();
  const all = await loadFaces();
  for (const char of new Set(text)) {
    const code = char.codePointAt(0)!;
    const face = all.find((f) => f.ranges.some(([a, b]) => code >= a && code <= b));
    if (face) files.add(face.file);
  }
  return Promise.all(
    [...files].map(async (file, i) => ({
      name: `noto-${i}`,
      data: await loadFont(file),
      weight: 700 as const,
      style: 'normal' as const,
    }))
  );
}

/** 分享到社群時顯示的預覽圖 */
export async function ogImage({ kicker, title }: { kicker: string; title: string }) {
  const fonts = await fontsFor(`Stack${kicker}${title}…`);
  return new ImageResponse(
    (
      <div
        style={{
          width: '100%', height: '100%', display: 'flex', flexDirection: 'column', justifyContent: 'space-between',
          padding: 80, background: '#ffffff', color: '#1d1d1f', fontFamily: fonts.map((f) => f.name).join(', '),
        }}
      >
        <div style={{ display: 'flex', fontSize: 34, color: '#0071e3' }}>{kicker}</div>
        <div style={{ display: 'flex', fontSize: title.length > 24 ? 64 : 80, lineHeight: 1.3 }}>{title}</div>
        <div style={{ display: 'flex', fontSize: 34, color: '#6e6e73' }}>Stack</div>
      </div>
    ),
    { ...OG_SIZE, fonts }
  );
}
