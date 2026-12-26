import type { TraceScenario } from '../types';
import oppositeSum from './opposite-sum.json';
import oppositeShrink from './opposite-shrink.json';
import sameDirection from './same-direction.json';
import nextGreater from './next-greater.json';
import rectangle from './rectangle.json';
import lexicographic from './lexicographic.json';
import monotoneQueue from './monotone-queue.json';
import prefixRange from './prefix-range.json';
import prefixHash from './prefix-hash.json';
import differenceArray from './difference-array.json';
import topK from './top-k.json';
import greedyHeap from './greedy-heap.json';
import sweepHeap from './sweep-heap.json';
import ufCount from './uf-count.json';
import ufGroup from './uf-group.json';
import ufSize from './uf-size.json';
import dpLinear from './dp-linear.json';
import knapsack from './knapsack.json';
import seqDp from './seq-dp.json';
import sortMatch from './sort-match.json';
import greedyInterval from './greedy-interval.json';
import greedyReach from './greedy-reach.json';
import btSubset from './bt-subset.json';
import btPermutation from './bt-permutation.json';
import btConstraint from './bt-constraint.json';
import gridDfs from './grid-dfs.json';
import bfsShortest from './bfs-shortest.json';
import topoSort from './topo-sort.json';
import dijkstra from './dijkstra.json';
import bellmanFord from './bellman-ford.json';
import floyd from './floyd.json';
import bitBasic from './bit-basic.json';
import bitXor from './bit-xor.json';
import mathGcd from './math-gcd.json';
import mathSieve from './math-sieve.json';
import strKmp from './str-kmp.json';
import strPalindrome from './str-palindrome.json';
import strHash from './str-hash.json';
import strTrie from './str-trie.json';
import listPointer from './list-pointer.json';
import treeDfs from './tree-dfs.json';
import treeBfs from './tree-bfs.json';

/**
 * 逐步軌跡演示的資料。每個 JSON 由 scripts/generate/gen_traces.py 產生（不要手改）；
 * 新增一個軌跡時，在這裡登記，並讓課程的 `viz` 指向它的 id。
 */
export const traces: Record<string, TraceScenario> = {
  'opposite-sum': oppositeSum as unknown as TraceScenario,
  'opposite-shrink': oppositeShrink as unknown as TraceScenario,
  'same-direction': sameDirection as unknown as TraceScenario,
  'next-greater': nextGreater as unknown as TraceScenario,
  'rectangle': rectangle as unknown as TraceScenario,
  'lexicographic': lexicographic as unknown as TraceScenario,
  'monotone-queue': monotoneQueue as unknown as TraceScenario,
  'prefix-range': prefixRange as unknown as TraceScenario,
  'prefix-hash': prefixHash as unknown as TraceScenario,
  'difference-array': differenceArray as unknown as TraceScenario,
  'top-k': topK as unknown as TraceScenario,
  'greedy-heap': greedyHeap as unknown as TraceScenario,
  'sweep-heap': sweepHeap as unknown as TraceScenario,
  'uf-count': ufCount as unknown as TraceScenario,
  'uf-group': ufGroup as unknown as TraceScenario,
  'uf-size': ufSize as unknown as TraceScenario,
  'dp-linear': dpLinear as unknown as TraceScenario,
  'knapsack': knapsack as unknown as TraceScenario,
  'seq-dp': seqDp as unknown as TraceScenario,
  'sort-match': sortMatch as unknown as TraceScenario,
  'greedy-interval': greedyInterval as unknown as TraceScenario,
  'greedy-reach': greedyReach as unknown as TraceScenario,
  'bt-subset': btSubset as unknown as TraceScenario,
  'bt-permutation': btPermutation as unknown as TraceScenario,
  'bt-constraint': btConstraint as unknown as TraceScenario,
  'grid-dfs': gridDfs as unknown as TraceScenario,
  'bfs-shortest': bfsShortest as unknown as TraceScenario,
  'topo-sort': topoSort as unknown as TraceScenario,
  'dijkstra': dijkstra as unknown as TraceScenario,
  'bellman-ford': bellmanFord as unknown as TraceScenario,
  'floyd': floyd as unknown as TraceScenario,
  'bit-basic': bitBasic as unknown as TraceScenario,
  'bit-xor': bitXor as unknown as TraceScenario,
  'math-gcd': mathGcd as unknown as TraceScenario,
  'math-sieve': mathSieve as unknown as TraceScenario,
  'str-kmp': strKmp as unknown as TraceScenario,
  'str-palindrome': strPalindrome as unknown as TraceScenario,
  'str-hash': strHash as unknown as TraceScenario,
  'str-trie': strTrie as unknown as TraceScenario,
  'list-pointer': listPointer as unknown as TraceScenario,
  'tree-dfs': treeDfs as unknown as TraceScenario,
  'tree-bfs': treeBfs as unknown as TraceScenario,
};
