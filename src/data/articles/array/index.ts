// 由 scripts/generate/gen_array_viz.py 產生，不要手改。
import type { ArrayScenario } from './types';
import acAutomaton from './ac-automaton.json';
import astarGrid from './astar-grid.json';
import binaryAnswer from './binary-answer.json';
import binaryLowerBound from './binary-lower-bound.json';
import bitOps from './bit-ops.json';
import candy from './candy.json';
import diffArray from './diff-array.json';
import dpCoinChange from './dp-coin-change.json';
import dpHouseRobber from './dp-house-robber.json';
import dpKnapsack from './dp-knapsack.json';
import dpLcs from './dp-lcs.json';
import dpMinPath from './dp-min-path.json';
import dpStockCooldown from './dp-stock-cooldown.json';
import dynamicArray from './dynamic-array.json';
import editDistance from './edit-distance.json';
import euclid from './euclid.json';
import fenwick from './fenwick.json';
import grayCode from './gray-code.json';
import hashChaining from './hash-chaining.json';
import heapArray from './heap-array.json';
import insertionSort from './insertion-sort.json';
import intervalSchedule from './interval-schedule.json';
import jumpGame from './jump-game.json';
import kernighan from './kernighan.json';
import kmpPrefix from './kmp-prefix.json';
import largestRectangle from './largest-rectangle.json';
import manacher from './manacher.json';
import mergeSort from './merge-sort.json';
import monostackNextGreater from './monostack-next-greater.json';
import prefixSum from './prefix-sum.json';
import quickselect from './quickselect.json';
import removeDuplicates from './remove-duplicates.json';
import rollingHash from './rolling-hash.json';
import sieve from './sieve.json';
import subsetsCascade from './subsets-cascade.json';
import suffixArray from './suffix-array.json';
import twoSumSorted from './two-sum-sorted.json';
import windowFixed from './window-fixed.json';
import windowLongest from './window-longest.json';
import windowMaxDeque from './window-max-deque.json';
import windowShortest from './window-shortest.json';
import zFunction from './z-function.json';

export const arrayScenarios: Record<string, ArrayScenario> = {
  'ac-automaton': acAutomaton as unknown as ArrayScenario,
  'astar-grid': astarGrid as unknown as ArrayScenario,
  'binary-answer': binaryAnswer as unknown as ArrayScenario,
  'binary-lower-bound': binaryLowerBound as unknown as ArrayScenario,
  'bit-ops': bitOps as unknown as ArrayScenario,
  'candy': candy as unknown as ArrayScenario,
  'diff-array': diffArray as unknown as ArrayScenario,
  'dp-coin-change': dpCoinChange as unknown as ArrayScenario,
  'dp-house-robber': dpHouseRobber as unknown as ArrayScenario,
  'dp-knapsack': dpKnapsack as unknown as ArrayScenario,
  'dp-lcs': dpLcs as unknown as ArrayScenario,
  'dp-min-path': dpMinPath as unknown as ArrayScenario,
  'dp-stock-cooldown': dpStockCooldown as unknown as ArrayScenario,
  'dynamic-array': dynamicArray as unknown as ArrayScenario,
  'edit-distance': editDistance as unknown as ArrayScenario,
  'euclid': euclid as unknown as ArrayScenario,
  'fenwick': fenwick as unknown as ArrayScenario,
  'gray-code': grayCode as unknown as ArrayScenario,
  'hash-chaining': hashChaining as unknown as ArrayScenario,
  'heap-array': heapArray as unknown as ArrayScenario,
  'insertion-sort': insertionSort as unknown as ArrayScenario,
  'interval-schedule': intervalSchedule as unknown as ArrayScenario,
  'jump-game': jumpGame as unknown as ArrayScenario,
  'kernighan': kernighan as unknown as ArrayScenario,
  'kmp-prefix': kmpPrefix as unknown as ArrayScenario,
  'largest-rectangle': largestRectangle as unknown as ArrayScenario,
  'manacher': manacher as unknown as ArrayScenario,
  'merge-sort': mergeSort as unknown as ArrayScenario,
  'monostack-next-greater': monostackNextGreater as unknown as ArrayScenario,
  'prefix-sum': prefixSum as unknown as ArrayScenario,
  'quickselect': quickselect as unknown as ArrayScenario,
  'remove-duplicates': removeDuplicates as unknown as ArrayScenario,
  'rolling-hash': rollingHash as unknown as ArrayScenario,
  'sieve': sieve as unknown as ArrayScenario,
  'subsets-cascade': subsetsCascade as unknown as ArrayScenario,
  'suffix-array': suffixArray as unknown as ArrayScenario,
  'two-sum-sorted': twoSumSorted as unknown as ArrayScenario,
  'window-fixed': windowFixed as unknown as ArrayScenario,
  'window-longest': windowLongest as unknown as ArrayScenario,
  'window-max-deque': windowMaxDeque as unknown as ArrayScenario,
  'window-shortest': windowShortest as unknown as ArrayScenario,
  'z-function': zFunction as unknown as ArrayScenario,
};
