const fs = require('fs');
const path = require('path');
const matter = require('gray-matter');

const articlesDir = path.join(process.cwd(), 'src', 'content', 'articles');
const searchIndexPath = path.join(process.cwd(), 'public', 'search-index.json');
const articleTreePath = path.join(process.cwd(), 'public', 'article-tree.json');

/**
 * 生成搜尋索引
 * 掃描 articles 資料夾中的所有 markdown 檔案
 * 提取標題、描述、標籤、內容摘要等資訊
 */
function generateSearchIndex() {
  const searchIndex = [];

  // 讀取 articles 資料夾
  const folders = fs.readdirSync(articlesDir).filter(item => {
    const itemPath = path.join(articlesDir, item);
    return fs.statSync(itemPath).isDirectory() && /^\d+$/.test(item);
  });

  folders.forEach(folder => {
    const folderPath = path.join(articlesDir, folder);
    const files = fs.readdirSync(folderPath).filter(file =>
      file.endsWith('.md') && !file.startsWith('Config')
    );

    files.forEach(file => {
      const filePath = path.join(folderPath, file);
      const fileContent = fs.readFileSync(filePath, 'utf-8');

      try {
        const { data, content } = matter(fileContent);

        // 提取內容摘要（前 200 字）
        const plainContent = content
          .replace(/```[\s\S]*?```/g, '') // 移除程式碼區塊
          .replace(/<graph-viz[^>]*><\/graph-viz>/g, '') // 移除圖演示的嵌入標籤
          .replace(/<array-viz[^>]*><\/array-viz>/g, '') // 移除陣列演示的嵌入標籤
          .replace(/#+\s/g, '') // 移除標題符號
          .replace(/\*\*/g, '') // 移除粗體
          .replace(/\*/g, '') // 移除斜體
          .replace(/\[([^\]]+)\]\([^\)]+\)/g, '$1') // 移除連結，保留文字
          .replace(/\n+/g, ' ') // 換行改為空格
          .trim();

        // 草稿不放內文摘要
        const excerpt = data.draft ? '' : plainContent.substring(0, 200);

        // 從檔名中提取 slug
        const slug = file.replace('.md', '');

        searchIndex.push({
          id: `${folder}-${slug}`,
          title: data.title || file.replace('.md', ''),
          description: data.description || '',
          tags: data.tags || [],
          folder: folder,
          slug: slug,
          path: `/articles/${folder}/${slug}`,
          excerpt: excerpt,
          order: data.order ?? 999,
          draft: data.draft || false,
        });
      } catch (error) {
        console.error(`Error parsing ${file}:`, error.message);
      }
    });
  });

  // 按資料夾和順序排序
  searchIndex.sort((a, b) => {
    if (a.folder !== b.folder) {
      return a.folder.localeCompare(b.folder);
    }
    return a.order - b.order;
  });

  // 確保 public 資料夾存在
  const publicDir = path.join(process.cwd(), 'public');
  if (!fs.existsSync(publicDir)) {
    fs.mkdirSync(publicDir, { recursive: true });
  }

  // 寫入 JSON 檔案
  fs.writeFileSync(
    searchIndexPath,
    JSON.stringify({ articles: searchIndex }, null, 2),
    'utf-8'
  );

  console.log(`✅ Search index generated: ${searchIndex.length} articles`);
  console.log(`📁 Output: ${searchIndexPath}`);
}

/**
 * 生成文章樹狀結構
 * 用於 Sidebar 顯示
 */
function generateArticleTree() {
  const tree = [];

  // 讀取 articles 資料夾
  const folders = fs.readdirSync(articlesDir).filter(item => {
    const itemPath = path.join(articlesDir, item);
    return fs.statSync(itemPath).isDirectory() && !item.startsWith('_');
  }).sort();

  folders.forEach(folder => {
    const folderPath = path.join(articlesDir, folder);
    const configPath = path.join(folderPath, 'Config.md');

    // 讀取 Config.md 獲取資料夾標題
    let folderTitle = folder;
    let folderOrder = parseInt(folder) || 0;

    if (fs.existsSync(configPath)) {
      try {
        const configContent = fs.readFileSync(configPath, 'utf-8');
        const { data } = matter(configContent);
        folderTitle = data.title || folder;
        folderOrder = data.order || folderOrder;
      } catch (error) {
        console.error(`Error parsing Config.md in ${folder}:`, error.message);
      }
    }

    // 獲取資料夾內的所有文章
    const files = fs.readdirSync(folderPath).filter(file =>
      file.endsWith('.md') && !file.startsWith('Config')
    );

    const children = [];

    files.forEach(file => {
      const filePath = path.join(folderPath, file);
      try {
        const fileContent = fs.readFileSync(filePath, 'utf-8');
        const { data } = matter(fileContent);

        // 跳過草稿
        if (data.draft) {
          return;
        }

        const slug = file.replace('.md', '');

        children.push({
          title: data.title || slug,
          path: `/articles/${folder}/${slug}`,
          order: data.order ?? 999,
        });
      } catch (error) {
        console.error(`Error parsing ${file}:`, error.message);
      }
    });

    // 按 order 排序子項目
    children.sort((a, b) => a.order - b.order);

    // 只有當資料夾有非草稿文章時才加入樹狀結構
    if (children.length > 0) {
      tree.push({
        title: folderTitle,
        path: `/articles/${folder}`,
        order: folderOrder,
        isFolder: true,
        children: children,
      });
    }
  });

  // 按 order 排序
  tree.sort((a, b) => a.order - b.order);

  // 寫入 JSON 檔案
  fs.writeFileSync(
    articleTreePath,
    JSON.stringify(tree, null, 2),
    'utf-8'
  );

  console.log(`✅ Article tree generated: ${tree.length} folders`);
  console.log(`📁 Output: ${articleTreePath}`);
}


/**
 * 生成題目搜尋索引（public/problem-index.json）
 * 來源：src/data/allTopicsData.json（刷題題庫）、problemLevels.json（官方難度）、problemLists.json（常見題單）
 * 同一題可能出現在好幾個主題：只保留第一次出現的位置作為跳轉目標，另外記下出現的主題數
 */
function generateProblemIndex() {
  const dataDir = path.join(process.cwd(), 'src', 'data');
  const outPath = path.join(process.cwd(), 'public', 'problem-index.json');
  const topics = JSON.parse(fs.readFileSync(path.join(dataDir, 'allTopicsData.json'), 'utf-8'));
  const levels = JSON.parse(fs.readFileSync(path.join(dataDir, 'problemLevels.json'), 'utf-8')).levels;
  const lists = JSON.parse(fs.readFileSync(path.join(dataDir, 'problemLists.json'), 'utf-8')).lists;

  const levelOf = new Map();
  for (const [level, numbers] of Object.entries(levels)) for (const n of numbers) levelOf.set(n, level);
  const listOrder = ['top100', 'lc75', 'top150', 'blind75', 'neetcode150'];
  const listsOf = (n) => listOrder.filter((id) => (lists[id] || []).includes(n));

  // 為了縮小檔案：欄位用短名稱，章節標題放在共用的 chapters 陣列裡
  // n 題號、i 題目 id、t 標題、s LeetCode slug、tp 主題、c 章節（chapters 的索引）、
  // p 是否 Premium、lv 難度、ls 題單、o 也出現在哪些主題
  const chapterIndex = new Map();
  const chapterTitles = [];
  const byNumber = new Map();
  topics.forEach((chapters, index) => {
    const topicId = index + 1;
    for (const chapter of chapters)
      for (const sub of chapter.subsections)
        for (const p of sub.problems) {
          const hit = byNumber.get(p.number);
          if (hit) {
            if (hit.tp !== topicId && !(hit.o || []).includes(topicId)) hit.o = [...(hit.o || []), topicId];
            continue;
          }
          const key = `${topicId}/${chapter.title}`;
          if (!chapterIndex.has(key)) {
            chapterIndex.set(key, chapterTitles.length);
            chapterTitles.push(chapter.title);
          }
          const entry = {
            n: p.number,
            i: p.id,
            t: p.title,
            s: (p.url.match(/problems\/([^/]+)/) || [])[1] || '',
            tp: topicId,
            c: chapterIndex.get(key),
          };
          if (p.isPremium) entry.p = 1;
          const level = levelOf.get(p.number);
          if (level) entry.lv = level;
          const ls = listsOf(p.number);
          if (ls.length) entry.ls = ls;
          byNumber.set(p.number, entry);
        }
  });

  // 首頁只需要各主題有哪些題號，獨立成小檔案，避免載入整個題庫
  const members = Object.fromEntries(
    topics.map((chapters, i) => [i + 1, [...new Set(chapters.flatMap((c) => c.subsections.flatMap((s) => s.problems.map((p) => p.number))))]])
  );
  fs.writeFileSync(path.join(dataDir, 'topicMembers.json'), JSON.stringify(members) + '\n', 'utf-8');

  const problems = [...byNumber.values()].sort((a, b) => a.n - b.n);
  fs.writeFileSync(outPath, JSON.stringify({ chapters: chapterTitles, problems }), 'utf-8');
  console.log(`✅ Problem index generated: ${problems.length} problems`);
  console.log(`📁 Output: ${outPath}`);
}

// 執行生成
generateSearchIndex();
generateArticleTree();
generateProblemIndex();
