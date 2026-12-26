import slidingWindow from './sliding-window.json';
import binarySearch from './binary-search.json';
import twoPointers from './two-pointers.json';
import monotonicStack from './monotonic-stack.json';
import prefixSum from './prefix-sum.json';
import heap from './heap.json';
import unionFind from './union-find.json';
import dp from './dp.json';
import greedy from './greedy.json';
import backtracking from './backtracking.json';
import graphSearch from './graph-search.json';
import shortestPath from './shortest-path.json';
import linkedTree from './linked-tree.json';
import bitMath from './bit-math.json';
import stringBasics from './string-basics.json';
import recognizerData from './recognizer.json';
import { topicOrder } from './path';
import type {
  Pattern,
  PatternTopic,
  PatternTopicWithPatterns,
  RecognizerData,
} from './types';

export * from './types';
export * from './path';

type RawTopic = { topic: PatternTopic; patterns: Pattern[] };

const raw: RawTopic[] = [slidingWindow, binarySearch, twoPointers, monotonicStack, prefixSum, heap, unionFind, dp, greedy, backtracking, graphSearch, shortestPath, linkedTree, bitMath, stringBasics] as unknown as RawTopic[];

/** 所有「技巧」主題；新增主題時，在 raw 陣列加入新的 JSON 即可（順序由 path.json 的學習路線決定） */
export const patternTopics: PatternTopicWithPatterns[] = raw
  .map((r) => ({
    ...r.topic,
    patterns: [...r.patterns].sort((a, b) => a.order - b.order),
  }))
  .sort((a, b) => topicOrder.indexOf(a.id) - topicOrder.indexOf(b.id));

/** 依學習路線排列的所有技巧課（跨主題的上一課、下一課就是照這個順序） */
export const allPatterns: Pattern[] = patternTopics.flatMap((t) => t.patterns);

/** 學習順序裡，前一課與後一課；第一課沒有前一課，最後一課沒有下一課 */
export function adjacentLessons(patternId: string): { prev: Pattern | null; next: Pattern | null } {
  const i = allPatterns.findIndex((p) => p.id === patternId);
  return {
    prev: i > 0 ? allPatterns[i - 1] : null,
    next: i >= 0 && i < allPatterns.length - 1 ? allPatterns[i + 1] : null,
  };
}

export const recognizer = recognizerData as unknown as RecognizerData;

export function getPattern(id: string): Pattern | undefined {
  return allPatterns.find((p) => p.id === id);
}

export function getTopicOf(patternId: string): PatternTopicWithPatterns | undefined {
  return patternTopics.find((t) => t.patterns.some((p) => p.id === patternId));
}
