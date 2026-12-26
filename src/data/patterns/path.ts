import pathData from './path.json';
import type { LearningPath, PathNode, PathStage } from './types';

export const learningPath = pathData as unknown as LearningPath;

/** 路線上的所有節點，依學習順序 */
export const pathNodes: PathNode[] = learningPath.stages.flatMap((s) => s.nodes);

/** 已有課程的主題 id，依學習順序 */
export const topicOrder: string[] = pathNodes.flatMap((n) => (n.topic ? [n.topic] : []));

export function getNode(id: string): PathNode | undefined {
  return pathNodes.find((n) => n.id === id);
}

export function getStageOfTopic(topicId: string): PathStage | undefined {
  return learningPath.stages.find((s) => s.nodes.some((n) => n.topic === topicId));
}

export function getNodeOfTopic(topicId: string): PathNode | undefined {
  return pathNodes.find((n) => n.topic === topicId);
}
