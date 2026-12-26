// 由螺旋球體產生 Stack 的所有圖示：PWA 圖示、favicon、頂欄標誌
// 用法：node scripts/generate/generate-icons.js（調整造型請改 scripts/generate/spiral-logo.js 或下方的 BIG／MID／SMALL）
const path = require('path');
const fs = require('fs');
const root = path.join(__dirname, '..', '..');
const sharp = require('sharp');
const { spiralMarkup } = require('./spiral-logo.js');

// 依顯示尺寸選擇：大圖多繞幾圈、線細；小圖少繞幾圈、線粗，避免糊在一起
const BIG = { turns: 5.5, stroke: 3.2, backOpacity: 0.32, latMax: 80 };
const MID = { turns: 4, stroke: 4.2, backOpacity: 0.32 };
const SMALL = { turns: 3, stroke: 5.4, backOpacity: 0.35, latMax: 72 };

function iconSvg(size, content, opts) {
  const inner = size * content;
  const offset = (size - inner) / 2;
  const scale = inner / 64;
  return Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
  <rect width="${size}" height="${size}" fill="#FFFFFF"/>
  <g transform="translate(${offset} ${offset}) scale(${scale})">${spiralMarkup(opts)}</g>
</svg>`);
}

// favicon：透明底，可能出現在深色分頁上，所以不用白色細縫
fs.writeFileSync(
  path.join(root, 'public/favicon.svg'),
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">${spiralMarkup({ ...MID, gap: 0 })}</svg>\n`
);

// 頂欄標誌：放在白色頂欄上，直接內嵌進元件
fs.writeFileSync(
  path.join(root, 'src/components/brand/logoMarkup.ts'),
  `// 由 scripts/generate/generate-icons.js 產生的 Stack 螺旋標誌（64×64 座標），請勿手動編輯\nexport const LOGO_MARKUP =\n  ${JSON.stringify(spiralMarkup(MID))};\n`
);

const out = path.join(root, 'public/icons');
const jobs = [
  ['icon-192.png', 192, 0.86, BIG],
  ['icon-512.png', 512, 0.86, BIG],
  ['icon-maskable-512.png', 512, 0.7, BIG],
  ['apple-touch-icon.png', 180, 0.82, BIG],
  ['icon-32.png', 32, 0.96, SMALL],
];
Promise.all(
  jobs.map(([name, size, content, opts]) =>
    sharp(iconSvg(size, content, opts)).png({ compressionLevel: 9 }).toFile(path.join(out, name))
      .then((i) => `${name} ${i.width}x${i.height} ${i.size}B`)
  )
).then((r) => console.log(r.join('\n')));
