/**
 * 課程題單的進度操作，對照專案真實的題庫與儲存格式（build / compress）做往返測試。
 * 需要能直接執行 TypeScript 並解析 `@/` 別名的工具，例如：
 *   npx tsx tests/patterns/progress.integration.test.ts
 */
import assert from 'node:assert/strict';
import { allTopicsData } from '../../src/data/allTopicsData';
import { build, compress, emptyStore } from '../../src/lib/progressStore';
import { completedKeys, progressKey, setCompleted } from '../../src/lib/patterns/progress';
import sliding from '../../src/data/patterns/sliding-window.json';
import binary from '../../src/data/patterns/binary-search.json';
import twoPointers from '../../src/data/patterns/two-pointers.json';
import monotonicStack from '../../src/data/patterns/monotonic-stack.json';
import prefixSum from '../../src/data/patterns/prefix-sum.json';
import heapTopic from '../../src/data/patterns/heap.json';
import unionFind from '../../src/data/patterns/union-find.json';
import dpTopic from '../../src/data/patterns/dp.json';
import greedyTopic from '../../src/data/patterns/greedy.json';
import backtrackingTopic from '../../src/data/patterns/backtracking.json';
import graphTopic from '../../src/data/patterns/graph-search.json';
import shortestTopic from '../../src/data/patterns/shortest-path.json';
import linkedTreeTopic from '../../src/data/patterns/linked-tree.json';
import bitMathTopic from '../../src/data/patterns/bit-math.json';
import stringTopic from '../../src/data/patterns/string-basics.json';
import type { TopicProgress } from '../../src/types';

const catalog = allTopicsData;
const fresh = () => build(catalog, emptyStore);
/** 模擬存進 localStorage 再讀出來 */
const roundTrip = (p: TopicProgress[]) => build(catalog, JSON.parse(JSON.stringify(compress(p, catalog))));
const keys = (p: TopicProgress[]) => [...completedKeys(p)].sort();
const instances = (p: TopicProgress[], topicId: number, id: string) =>
  p
    .filter((tp) => tp.topicId === topicId)
    .flatMap((tp) => tp.chapters.flatMap((c) => c.subsections.flatMap((s) => s.problems)))
    .filter((x) => x.id === id);

// 1) 起始沒有任何完成
const p0 = fresh();
assert.deepEqual(keys(p0), []);

// 2) 完成一題；原本的進度物件不能被改動
const p1 = setCompleted(p0, 1, 'lc3', true);
assert.deepEqual(keys(p1), ['1:lc3']);
assert.deepEqual(keys(p0), [], '不能修改傳入的進度');
assert.ok(instances(p1, 1, 'lc3')[0].completedAt, '完成時要有完成時間');

// 3) 存進儲存格式再讀回來，結果一致
assert.deepEqual(keys(roundTrip(p1)), ['1:lc3']);

// 4) 同一題出現在多個主題時，只改指定的主題（LC 1493 同時在主題 1 與 7）
assert.ok(instances(p0, 1, 'lc1493').length > 0 && instances(p0, 7, 'lc1493').length > 0, '前提：lc1493 在主題 1 與 7');
const p2 = setCompleted(p0, 1, 'lc1493', true);
assert.deepEqual(keys(p2), ['1:lc1493']);
assert.deepEqual(keys(roundTrip(p2)), ['1:lc1493'], '存取之後仍然不影響主題 7');

// 5) 同一主題內重複出現的題（LC 438 在主題 1 出現兩次）：兩筆都要一起完成
const dup = instances(p0, 1, 'lc438');
assert.ok(dup.length >= 2, '前提：lc438 在主題 1 重複出現');
const p3 = setCompleted(p0, 1, 'lc438', true);
assert.ok(instances(p3, 1, 'lc438').every((x) => x.completed), '重複的題目要一起完成');
assert.ok(instances(roundTrip(p3), 1, 'lc438').every((x) => x.completed));

// 6) 取消完成：回到沒有任何完成，儲存格式也回到空的
const p4 = setCompleted(p1, 1, 'lc3', false);
assert.deepEqual(keys(p4), []);
assert.equal(instances(p4, 1, 'lc3')[0].completedAt, undefined);
assert.deepEqual(compress(p4, catalog), emptyStore);

// 7) 重複設成同一個狀態不會改動完成時間
const again = setCompleted(p1, 1, 'lc3', true);
assert.equal(instances(again, 1, 'lc3')[0].completedAt, instances(p1, 1, 'lc3')[0].completedAt);

// 8) 回歸：兩個主題的完成狀態不同時，切換一邊不能影響另一邊（舊的「逐筆翻轉」會出錯）
const mixed = setCompleted(p0, 7, 'lc1493', true); // 只有主題 7 完成
const toggled = setCompleted(mixed, 1, 'lc1493', true); // 在主題 1 完成它
assert.deepEqual(keys(toggled), ['1:lc1493', '7:lc1493']);
const untoggled = setCompleted(toggled, 1, 'lc1493', false);
assert.deepEqual(keys(untoggled), ['7:lc1493'], '取消主題 1 不能動到主題 7');

// 9) 課程裡的每一題都對得到題庫，而且用它所屬的主題可以成功勾選
const firstTopic = new Map<number, number>();
catalog.forEach((chapters, ti) =>
  chapters.forEach((c) => c.subsections.forEach((s) => s.problems.forEach((p) => {
    const n = Number(p.number);
    if (!firstTopic.has(n)) firstTopic.set(n, Number(p.topicId));
  })))
);
let checked = 0;
for (const pattern of [...sliding.patterns, ...binary.patterns, ...twoPointers.patterns, ...monotonicStack.patterns, ...prefixSum.patterns, ...heapTopic.patterns, ...unionFind.patterns, ...dpTopic.patterns, ...greedyTopic.patterns, ...backtrackingTopic.patterns, ...graphTopic.patterns, ...shortestTopic.patterns, ...linkedTreeTopic.patterns, ...bitMathTopic.patterns, ...stringTopic.patterns]) {
  for (const pr of pattern.problems) {
    const topicId = firstTopic.get(pr.number);
    assert.ok(topicId, `LC ${pr.number} 不在題庫中`);
    const after = setCompleted(p0, topicId, `lc${pr.number}`, true);
    assert.deepEqual(keys(after), [progressKey(topicId, `lc${pr.number}`)], `LC ${pr.number} 無法勾選`);
    checked++;
  }
}
console.log(`progress integration: all tests passed (${checked} 題逐一驗證可勾選)`);
