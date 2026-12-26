import type { GraphScenario } from './types';
import bfsOrder from './bfs-order.json';
import dfsOrder from './dfs-order.json';
import unionFind from './union-find.json';
import topoKahn from './topo-kahn.json';
import dijkstra from './dijkstra.json';
import bellmanFord from './bellman-ford.json';
import floyd from './floyd.json';
import tarjanScc from './tarjan-scc.json';
import kruskal from './kruskal.json';
import prim from './prim.json';
import hungarian from './hungarian.json';
import maxFlow from './max-flow.json';
import bipartiteColor from './bipartite-color.json';
import bipartiteOdd from './bipartite-odd.json';
import bridges from './bridges.json';
import gridFlood from './grid-flood.json';
import gridMultibfs from './grid-multibfs.json';
import bstInorder from './bst-inorder.json';
import treeLca from './tree-lca.json';

/**
 * 文章裡 <graph-viz data-id="…"> 用的演示資料。每個 JSON 由 scripts/generate/gen_graph_viz.py 產生
 * （--check 確認沒過期），正確性由 tests/articles/test_graph_viz.py 驗證。
 */
export const graphScenarios: Record<string, GraphScenario> = {
  'bfs-order': bfsOrder as unknown as GraphScenario,
  'dfs-order': dfsOrder as unknown as GraphScenario,
  'union-find': unionFind as unknown as GraphScenario,
  'topo-kahn': topoKahn as unknown as GraphScenario,
  dijkstra: dijkstra as unknown as GraphScenario,
  'bellman-ford': bellmanFord as unknown as GraphScenario,
  floyd: floyd as unknown as GraphScenario,
  'tarjan-scc': tarjanScc as unknown as GraphScenario,
  kruskal: kruskal as unknown as GraphScenario,
  prim: prim as unknown as GraphScenario,
  hungarian: hungarian as unknown as GraphScenario,
  'max-flow': maxFlow as unknown as GraphScenario,
  'bipartite-color': bipartiteColor as unknown as GraphScenario,
  'bipartite-odd': bipartiteOdd as unknown as GraphScenario,
  bridges: bridges as unknown as GraphScenario,
  'grid-flood': gridFlood as unknown as GraphScenario,
  'grid-multibfs': gridMultibfs as unknown as GraphScenario,
  'bst-inorder': bstInorder as unknown as GraphScenario,
  'tree-lca': treeLca as unknown as GraphScenario,
};
