/**
 * 解析模板 .py 裡的 `# @phase` 標記。
 *
 * 模板每一行最後可以寫 `# @add 說明文字`，表示「這一行就是演示中的『加入』那一步」。
 * 顯示給使用者的程式碼會把標記拿掉、保留說明文字；視覺化則用標記來高亮目前正在執行的行。
 * 純函式、不依賴其他模組，可直接用 Node 測試（tests/patterns/templateMarkers.test.mjs）。
 */
export interface CodeLine {
  text: string;
  /** 標記名稱，例如 add、check、mid；視覺化用它高亮目前這一步 */
  phase?: string;
}

const MARKER = /^(.*?)\s*#\s*@([a-z]+)\b\s*(.*)$/;

export function parseTemplate(source: string, options: { dropDocstring?: boolean } = {}): CodeLine[] {
  const lines = source.replace(/\n$/, '').split('\n');
  const out: CodeLine[] = [];
  let inDoc = false;
  for (const line of lines) {
    if (options.dropDocstring) {
      const t = line.trim();
      if (inDoc) {
        if (t.endsWith('"""')) inDoc = false;
        continue;
      }
      if (t.startsWith('"""')) {
        // 單行 docstring 開頭與結尾在同一行
        if (!(t.length > 3 && t.endsWith('"""'))) inDoc = true;
        continue;
      }
    }
    const m = MARKER.exec(line);
    if (!m) {
      out.push({ text: line });
      continue;
    }
    const [, code, phase, comment] = m;
    out.push({ text: comment ? `${code}  # ${comment}` : code, phase });
  }
  return out;
}

/** 拿掉標記後的原始碼，給「顯示與複製」用 */
export function stripMarkers(source: string): string {
  return parseTemplate(source)
    .map((l) => l.text)
    .join('\n');
}
