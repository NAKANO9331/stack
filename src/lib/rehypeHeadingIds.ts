import { visit } from "unist-util-visit";
import type { Element, Root, RootContent } from "hast";

export interface Heading {
  id: string;
  text: string;
  level: number;
}

function textOf(node: Root | RootContent): string {
  if (node.type === "text") return node.value;
  if ("children" in node) return node.children.map(textOf).join("");
  return "";
}

/**
 * 依出現順序替每個標題產生唯一 id，並收集到 options.headings 供目錄使用。
 * 目錄與內文共用同一份結果，同名標題也不會互相衝突。
 */
export default function rehypeHeadingIds(options: { headings: Heading[] }) {
  return (tree: Root) => {
    let index = 0;
    visit(tree, "element", (node: Element) => {
      const match = /^h([1-6])$/.exec(node.tagName);
      if (!match) return;
      const text = textOf(node).trim();
      const slug = text.toLowerCase().replace(/[^\w一-龥]+/g, "-");
      const id = `heading-${index++}-${slug}`;
      node.properties = { ...node.properties, id };
      options.headings.push({ id, text, level: Number(match[1]) });
    });
  };
}
